Add the module to the server wide modules, in `odoo.conf`:

    [options]
    server_wide_modules = base,web,openupgrade_extra

or on the command line with `--load=base,web,openupgrade_extra`. The
module must be in the `addons_path`; it does not need to be installed.

Each reactivation is logged at INFO level on the `ir.ui.view` logger:

    Reactivating view <name> (id <id>, xml_id <xml_id>) while loading its data

On this version, Odoo removes the `active` attribute from a `<template>` while
converting it, before the view is written. The module puts the attribute back on
the arch of the template, so the arch of a template declared inactive carries
that attribute after an update; without it, a template declared inactive by its
data would be reactivated by every update.

## Menus, ACLs and record rules

`ir.ui.menu` and `ir.access` (which holds both the access control lists and
the record rules in this version) are reactivated the same way,
and logged on the `odoo.models` logger:

    Reactivating <model> <name> (id <id>, xml_id <xml_id>) while loading its data

No other model is concerned: archived business records stay archived.

Reactivating an ACL or a record rule restores a permission or a restriction an
administrator may have removed on purpose. Drop the model from
`REACTIVATED_MODELS` in `odoo_patch/odoo/orm/models.py` if that is not wanted.

## Deleting a view

`inherit_id` is declared `ondelete='restrict'`: deleting a view that other
views inherit from raises a foreign key error, unless the caller requests a
cascade through the context, which only module uninstallation does.

With this module, deleting a view first deletes, through the ORM, the views
inheriting from it, deepest first, including the inactive ones; their
`ir.model.data` entries are removed with them, which a database cascade
would leave behind. Each deletion of descendants is logged at INFO level:

    Deleting <n> view(s) inheriting from the deleted one(s) (ids [<id>, ...])

Known limitations:

- `noupdate` views are never reloaded, hence never reactivated;
- the website COW copies of a template keep their own `active` value;
- a view deactivated by the data of another module is reactivated by the
  update of the module owning it, and deactivated again by the update of
  the module deactivating it: the final state depends on the last module
  updated.
