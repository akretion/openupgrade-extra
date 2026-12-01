# Copyright 2026 Akretion (http://www.akretion.com).
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import logging

from lxml import etree

from odoo.tests.common import TransactionCase, tagged
from odoo.tools.convert import xml_import

FORM_ARCH = '<form><field name="name"/></form>'
FORM_ARCH_V2 = '<form><field name="name"/><field name="email"/></form>'
TEMPLATE_ARCH = (
    '<t t-name="openupgrade_extra.test_template" active="False"><div>v1</div></t>'
)

VIEW_LOGGER = "odoo.addons.base.models.ir_ui_view"
# The level is passed as a number: odoo.netsvc registers level 25 under the
# name "INFO" (RUNBOT), so level="INFO" would filter out the real INFO logs.


@tagged("post_install", "-at_install")
class TestReactivateViewsOnLoad(TransactionCase):
    """Loading the data of a module restores the views it defines."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.View = cls.env["ir.ui.view"]

    def _load_view(self, xml_id, arch, update, noupdate=False, **values):
        return self.View._load_records(
            [
                {
                    "xml_id": xml_id,
                    "noupdate": noupdate,
                    "values": dict(values, arch=arch),
                }
            ],
            update=update,
        )

    def _record_view(self, xml_id, arch=FORM_ARCH, update=False, **values):
        return self._load_view(
            xml_id,
            arch,
            update,
            name=xml_id,
            model="res.partner",
            **values,
        )

    def test_reactivates_view_deactivated_in_database(self):
        """A view deactivated at runtime is reactivated by the module update."""
        view = self._record_view("openupgrade_extra.view_partner_form_test")
        self.assertTrue(view.active)
        view.write({"active": False})

        with self.assertLogs(VIEW_LOGGER, level=logging.INFO) as logs:
            updated = self._record_view(
                "openupgrade_extra.view_partner_form_test",
                arch=FORM_ARCH_V2,
                update=True,
            )

        self.assertTrue(updated.active)
        self.assertIn("Reactivating view", "\n".join(logs.output))

    def test_reactivates_view_whose_stored_arch_is_broken(self):
        """active and arch are written together, the new arch is the validated one."""
        xml_id = "openupgrade_extra.view_partner_form_broken_test"
        view = self._record_view(xml_id)
        # State left in the database by a previous update of the module.
        self.env.cr.execute(
            "UPDATE ir_ui_view SET active = false, arch_db = %s WHERE id = %s",
            ['{"en_US": "<form><field name=\\"unknown_field\\"/></form>"}', view.id],
        )
        view.invalidate_recordset(["active", "arch", "arch_db"])

        updated = self._record_view(xml_id, arch=FORM_ARCH_V2, update=True)

        self.assertTrue(updated.active)

    def test_keeps_view_deactivated_by_its_data(self):
        """A view whose data declares active=False is not reactivated."""
        xml_id = "openupgrade_extra.view_partner_form_disabled_test"
        view = self._record_view(xml_id, active=False)
        self.assertFalse(view.active)
        view.write({"active": True})

        updated = self._record_view(xml_id, update=True, active=False)

        self.assertFalse(updated.active)

    def test_keeps_template_declaring_active_as_attribute(self):
        """`<template active="False">` declares the field through its arch root."""
        xml_id = "openupgrade_extra.test_template"
        values = {
            "name": "Test template",
            "type": "qweb",
            "key": "openupgrade_extra.test_template",
        }
        view = self._load_view(xml_id, TEMPLATE_ARCH, False, **values)
        view.write({"active": False})

        updated = self._load_view(
            xml_id, TEMPLATE_ARCH.replace("v1", "v2"), True, **values
        )

        self.assertFalse(updated.active)

    def test_leaves_noupdate_view_deactivated(self):
        """noupdate data are never reloaded, so the view is left alone."""
        xml_id = "openupgrade_extra.view_partner_form_noupdate_test"
        view = self._record_view(xml_id, noupdate=True)
        view.write({"active": False})

        updated = self._record_view(xml_id, update=True, noupdate=True)

        self.assertFalse(updated.active)

    def test_keeps_active_view_active(self):
        """Reloading the data of an active view changes nothing."""
        xml_id = "openupgrade_extra.view_partner_form_active_test"
        self._record_view(xml_id)

        updated = self._record_view(xml_id, arch=FORM_ARCH_V2, update=True)

        self.assertTrue(updated.active)

    def test_template_declaration_survives_conversion(self):
        """A template declared inactive by its data stays inactive when reloaded."""
        xml_id = "openupgrade_extra.test_converted_template"
        view = self.View.create(
            {
                "name": "Converted template",
                "type": "qweb",
                "key": xml_id,
                "arch": f'<t t-name="{xml_id}"><div>v1</div></t>',
            }
        )
        self.env["ir.model.data"].create(
            {
                "module": "openupgrade_extra",
                "name": "test_converted_template",
                "model": "ir.ui.view",
                "res_id": view.id,
            }
        )
        view.write({"active": False})

        importer = xml_import(self.env, "openupgrade_extra", {}, "update")
        element = etree.fromstring(
            b'<template id="test_converted_template" active="False">'
            b"<div>v2</div></template>"
        )

        importer._tag_template(element)

        view.invalidate_recordset(["active", "arch", "arch_db"])
        self.assertFalse(view.active)
