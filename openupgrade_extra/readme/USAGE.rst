Add the module to the server wide modules, in ``odoo.conf``::

    [options]
    server_wide_modules = base,web,openupgrade_extra

or on the command line with ``--load=base,web,openupgrade_extra``. The module
must be in the ``addons_path``; it does not need to be installed.

Each reactivation is logged at INFO level on the ``ir.ui.view`` logger::

    Reactivating view <name> (id <id>, xml_id <xml_id>) while loading its data

Menus, ACLs and record rules
============================

``ir.ui.menu``, ``ir.model.access`` and ``ir.rule`` are reactivated the same
way, and logged on the ``odoo.models`` logger::

    Reactivating <model> <name> (id <id>, xml_id <xml_id>) while loading its data

No other model is concerned: archived business records stay archived.

Reactivating an ACL or a record rule restores a permission or a restriction an
administrator may have removed on purpose. Drop the model from
``REACTIVATED_MODELS`` in ``odoo_patch/odoo/models.py`` if that is not wanted.

Deleting a view
===============

``inherit_id`` is declared ``ondelete='restrict'``: deleting a view that other
views inherit from raises a foreign key error, unless ``_force_unlink`` is in
the context, which only module uninstallation sets.

With this module, deleting a view first deletes, through the ORM, the views
inheriting from it, deepest first, including the inactive ones; their
``ir.model.data`` entries are removed with them, which a database cascade
would leave behind. Each deletion of descendants is logged at INFO level::

    Deleting <n> view(s) inheriting from the deleted one(s) (ids [<id>, ...])

Known limitations:

* ``noupdate`` views are never reloaded, hence never reactivated;
* the website COW copies of a template keep their own ``active`` value;
* a view deactivated by the data of another module is reactivated by the update
  of the module owning it, and deactivated again by the update of the module
  deactivating it: the final state depends on the last module updated.
