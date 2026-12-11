# Copyright 2026 Akretion (http://www.akretion.com).
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import logging

from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestReactivateRecordsOnLoad(TransactionCase):
    """Menus, ACLs and record rules are reactivated like views."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.partner_model = cls.env.ref("base.model_res_partner")
        cls.group = cls.env.ref("base.group_portal")

    def _load(self, model, xml_id, update, **values):
        return self.env[model]._load_records(
            [{"xml_id": xml_id, "noupdate": False, "values": values}],
            update=update,
        )

    def _menu(self, xml_id, update=False, **values):
        return self._load(
            "ir.ui.menu", xml_id, update, name="OpenUpgrade extra menu", **values
        )

    def _access(self, xml_id, update=False, **values):
        defaults = {
            "name": "OpenUpgrade extra access",
            "model_id": self.partner_model.id,
            "operation": "r",
            "group_id": self.group.id,
        }
        return self._load("ir.access", xml_id, update, **dict(defaults, **values))

    def test_reactivates_menu(self):
        menu = self._menu("openupgrade_extra.test_menu")
        menu.write({"active": False})

        with self.assertLogs("odoo.models", level=logging.INFO) as logs:
            updated = self._menu("openupgrade_extra.test_menu", update=True)

        self.assertTrue(updated.active)
        self.assertIn("Reactivating ir.ui.menu", "\n".join(logs.output))

    def test_reactivates_access(self):
        access = self._access("openupgrade_extra.test_access")
        access.write({"active": False})

        updated = self._access("openupgrade_extra.test_access", update=True)

        self.assertTrue(updated.active)

    def test_reactivates_restriction(self):
        """A restriction is an access without group, on the same model."""
        xml_id = "openupgrade_extra.test_restriction"
        values = {"group_id": False, "domain": "[(1, '=', 1)]"}
        restriction = self._access(xml_id, **values)
        restriction.write({"active": False})

        updated = self._access(xml_id, update=True, **values)

        self.assertTrue(updated.active)

    def test_keeps_record_deactivated_by_its_data(self):
        """A record whose data declares active=False stays deactivated."""
        menu = self._menu("openupgrade_extra.test_menu_disabled", active=False)
        self.assertFalse(menu.active)
        menu.write({"active": True})

        updated = self._menu(
            "openupgrade_extra.test_menu_disabled", update=True, active=False
        )

        self.assertFalse(updated.active)

    def test_leaves_other_models_deactivated(self):
        """Only the whitelisted models are reactivated."""
        xml_id = "openupgrade_extra.test_partner"
        partner = self._load(
            "res.partner", xml_id, False, name="OpenUpgrade extra partner"
        )
        partner.write({"active": False})

        updated = self._load(
            "res.partner", xml_id, True, name="OpenUpgrade extra partner"
        )

        self.assertFalse(updated.active)
