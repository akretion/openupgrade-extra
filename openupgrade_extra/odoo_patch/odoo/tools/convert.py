# Copyright 2026 Akretion (http://www.akretion.com).
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
"""Keep the ``active`` declaration of a ``<template>`` in its arch.

Odoo 20 pops the ``active`` attribute from the template node while converting
it, so the declaration is lost before the view is written and nothing is left
to tell a view deactivated at runtime from a view whose data declares it.

This patch puts the attribute back on the arch node before it is serialised.
"""

from odoo.tools.convert import xml_import

_original_tag_template = xml_import._tag_template
_original_tag_record = xml_import._tag_record


def _tag_template(self, el):
    declared = el.get("active")
    self._oe_declared_active = declared if declared in ("True", "False") else None
    return _original_tag_template(self, el)


def _tag_record(self, rec, extra_vals=None):
    declared = getattr(self, "_oe_declared_active", None)
    if declared is not None:
        self._oe_declared_active = None
        for field in rec.iterchildren("field"):
            if field.get("name") == "arch" and len(field):
                field[0].set("active", declared)
    return _original_tag_record(self, rec, extra_vals)


xml_import._tag_template = _tag_template
xml_import._tag_record = _tag_record
