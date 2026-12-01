# Copyright 2026 Akretion (http://www.akretion.com).
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
"""Reactivate a deactivated view while the data of its module is loaded.

Loading the data of a module restores the arch of its views but never writes
the `active` field, unless the data declares it: a view deactivated from the
interface (or by another module's data) therefore stays deactivated forever,
even once its XML has been fixed.

This monkeypatch adds `active=True` to the values written on a view when it is
currently deactivated and the data being loaded does not declare `active`.

It is applied when the module is imported by the server, which makes it
effective for every data loading of the process, `base` included, without
being installed on any database (see `server_wide_modules`).
"""

import logging

from lxml import etree
from lxml.etree import LxmlError

from odoo.addons.base.models.ir_ui_view import (
    IrUiView as View,  # Odoo 19 renamed the model class
)

_logger = logging.getLogger("odoo.addons.base.models.ir_ui_view")

_original_load_records_write = View._load_records_write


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


View._load_records_write = _load_records_write
