# Copyright 2026 Akretion (http://www.akretion.com).
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
"""Reactivate deactivated menus, access control lists and record rules.

Loading the data of a module restores the records it defines but never writes
their `active` field unless the data declares it: a menu, an ACL or a record
rule deactivated from the interface stays deactivated forever, even once its
XML or CSV has been fixed. It is the same gap as for views, on the models where
a deactivation silently removes an entry point or a security restriction:
`ir.access` holds both the access control lists and the record rules in this
version.

The patch applies to `BaseModel._load_records_write`, which every model
shares, but only for the models of `REACTIVATED_MODELS`: reactivating every
record carrying an `active` field would resurrect business data (archived
products, partners, ...) on each module update.
"""

import logging

from odoo.models import BaseModel

_logger = logging.getLogger("odoo.models")

REACTIVATED_MODELS = ("ir.ui.menu", "ir.access")

_original_load_records_write = BaseModel._load_records_write


def _reactivate_values(record, values):
    """Return the values to write, activated when the record is currently
    deactivated and the data being loaded does not declare `active`."""
    if (
        record._name not in REACTIVATED_MODELS
        or "active" in values
        or "active" not in record._fields
        or record.active
    ):
        return values
    _logger.info(
        "Reactivating %s %s (id %s, xml_id %s) while loading its data",
        record._name,
        record.display_name,
        record.id,
        record.get_external_id().get(record.id, ""),
    )
    return dict(values, active=True)


def _load_records_write(self, values):
    if len(self) == 1:
        values = _reactivate_values(self, values)
    return _original_load_records_write(self, values)


BaseModel._load_records_write = _load_records_write
