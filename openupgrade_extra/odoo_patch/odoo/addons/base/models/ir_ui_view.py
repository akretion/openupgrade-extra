# Copyright 2026 Akretion (http://www.akretion.com).
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
"""Monkeypatches applied to ``ir.ui.view``.

Reactivating a deactivated view while the data of its module is loaded
----------------------------------------------------------------------

Loading the data of a module restores the arch of its views but never writes
the `active` field, unless the data declares it: a view deactivated from the
interface (or by another module's data) therefore stays deactivated forever,
even once its XML has been fixed.

The patch adds `active=True` to the values written on a view when it is
currently deactivated and the data being loaded does not declare `active`.

Deleting the views inheriting from a deleted view, before the parent
--------------------------------------------------------------------

`inherit_id` is declared `ondelete='restrict'`: deleting a view that other
views inherit from raises a foreign key error, unless the caller requests a
cascade in the context, which module uninstallation does. Unlinking the children
first, through the ORM, makes the deletion work in every case and removes
their `ir.model.data` entries, which a database cascade would leave behind.

Both patches are applied when the module is imported by the server, which
makes them effective for every data loading and every deletion of the
process, `base` included, without installing the module on a database (see
`server_wide_modules`).
"""

import logging

from lxml import etree
from lxml.etree import LxmlError

from odoo.addons.base.models.ir_ui_view import IrUiView as View  # renamed in 19

_logger = logging.getLogger("odoo.addons.base.models.ir_ui_view")

_original_load_records_write = View._load_records_write
_original_unlink = View.unlink


def _data_declares_active(values):
    """Whether the data being loaded declares the `active` field.

    A ``<template active="False"/>`` keeps the attribute on the root node of
    its arch, while ``odoo.tools.convert._tag_template()`` drops the field
    from the values when the template is updated. The arch is thus the only
    place left to know that the data does set the field.
    """
    arch = next(
        (values[key] for key in ("arch", "arch_base", "arch_db") if values.get(key)),
        None,
    )
    if not arch or isinstance(arch, dict):
        return False
    try:
        node = arch if hasattr(arch, "get") else etree.fromstring(arch)
    except LxmlError:
        return False
    return node.get("active") is not None


def _reactivate_values(view, values):
    """Return the values to write on `view`, activated when the view is
    currently deactivated and its data does not declare `active`.

    Deactivating a view is a runtime state (set from the interface or by
    another module's data) which loading the module owning the view must not
    preserve: the view is part of that module, loading its data restores it.
    A view whose own data declares `active` keeps the value from its data, be
    it True or False.
    """
    if "active" in values or view.active or _data_declares_active(values):
        return values
    _logger.info(
        "Reactivating view %s (id %s, xml_id %s) while loading its data",
        view.name,
        view.id,
        view.xml_id,
    )
    return dict(values, active=True)


def _load_records_write(self, values):
    return _original_load_records_write(self, _reactivate_values(self, values))


def _unlink(self):
    """Delete the views inheriting from the deleted ones, before the parents.

    The recursion goes through this same patch, so the deepest views are
    deleted first. Inactive children are part of the picture: a database
    cascade would delete them too, and leaving them behind would make the
    deletion of the parent fail.
    """
    children = self.with_context(active_test=False).inherit_children_ids
    if children:
        _logger.info(
            "Deleting %s view(s) inheriting from the deleted one(s) (ids %s)",
            len(children),
            children.ids,
        )
        children.unlink()
    return _original_unlink(self)


View._load_records_write = _load_records_write
View.unlink = _unlink
