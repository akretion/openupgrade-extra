# Copyright 2026 Akretion (http://www.akretion.com).
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.tests.common import TransactionCase, tagged

FORM_ARCH = '<form><field name="name"/></form>'
CHILD_ARCH = (
    '<data><field name="name" position="after">'
    '<field name="email"/></field></data>'
)
GRANDCHILD_ARCH = (
    '<data><field name="email" position="after">'
    '<field name="phone"/></field></data>'
)


@tagged("post_install", "-at_install")
class TestUnlinkViews(TransactionCase):
    """Deleting a view deletes the views inheriting from it, before it."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.View = cls.env["ir.ui.view"]

    def _record_view(self, xml_id, arch, **values):
        return self.View._load_records(
            [
                {
                    "xml_id": xml_id,
                    "noupdate": False,
                    "values": dict(values, arch=arch),
                }
            ],
            update=False,
        )

    def _create_tree(self, suffix):
        """A form view, a view inheriting from it and one inheriting from that."""
        prefix = "openupgrade_extra." + suffix
        parent = self._record_view(
            prefix + "_parent",
            FORM_ARCH,
            name=suffix + " parent",
            model="res.partner",
        )
        child = self._record_view(
            prefix + "_child",
            CHILD_ARCH,
            name=suffix + " child",
            model="res.partner",
            inherit_id=parent.id,
        )
        grandchild = self._record_view(
            prefix + "_grandchild",
            GRANDCHILD_ARCH,
            name=suffix + " grandchild",
            model="res.partner",
            inherit_id=child.id,
        )
        return parent, child, grandchild

    def test_unlink_deletes_descendants(self):
        """The whole inheriting chain is deleted with its parent."""
        parent, child, grandchild = self._create_tree("unlink_chain")

        parent.unlink()

        self.assertFalse((parent | child | grandchild).exists())

    def test_unlink_removes_xmlids_of_descendants(self):
        """The data entries of the descendants go away with them."""
        parent, child, grandchild = self._create_tree("unlink_xmlids")
        ids = (parent | child | grandchild).ids

        parent.unlink()

        self.assertFalse(
            self.env["ir.model.data"].search_count(
                [("model", "=", "ir.ui.view"), ("res_id", "in", ids)]
            )
        )

    def test_unlink_deletes_inactive_descendants(self):
        """An inactive view inheriting from the deleted one goes away too."""
        parent, child, grandchild = self._create_tree("unlink_inactive")
        child.write({"active": False})

        parent.unlink()

        self.assertFalse((parent | child | grandchild).exists())

    def test_unlink_parent_with_child_in_one_call(self):
        """Deleting a parent and its child together works in any order."""
        parent, child, _grandchild = self._create_tree("unlink_batch")

        (parent | child).unlink()

        self.assertFalse((parent | child).exists())

    def test_unlink_leaves_other_views_alone(self):
        """Only the descendants of the deleted view are removed."""
        parent, child, _grandchild = self._create_tree("unlink_target")
        other_parent, other_child, _other_grandchild = self._create_tree("unlink_other")

        parent.unlink()

        self.assertFalse((parent | child).exists())
        self.assertTrue((other_parent | other_child).exists())
