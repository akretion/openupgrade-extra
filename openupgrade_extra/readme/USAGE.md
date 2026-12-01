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

Known limitations:

- `noupdate` views are never reloaded, hence never reactivated;
- the website COW copies of a template keep their own `active` value;
- a view deactivated by the data of another module is reactivated by the
  update of the module owning it, and deactivated again by the update of
  the module deactivating it: the final state depends on the last module
  updated.
