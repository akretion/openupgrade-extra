This technical module contains monkeypatches loaded through
``server_wide_modules``, like ``openupgrade_framework``, and does not need to be
installed on a database.

Reactivating a deactivated view
===============================

Loading the data of a module restores the views it defines, but Odoo never
writes the ``active`` field of a view unless the data declares it. A view
deactivated from the interface, or by the data of another module, therefore
stays deactivated forever, even once its XML has been fixed.

This module reactivates such a view when the data of its module is loaded, and
keeps the views whose own data declares ``active`` untouched.

Reactivating deactivated menus, ACLs and record rules
=====================================================

The same gap exists for the records driving entry points and access rights: a
menu, an access control list or a record rule deactivated from the interface is
never restored when its module data is loaded again. The module reactivates them
too, unless their own data declares ``active``. No other model is touched, so
archived business records (products, partners, ...) stay archived.

Deleting a view that other views inherit from
=============================================

``inherit_id`` is declared ``ondelete='restrict'``, so deleting a view that
other views inherit from fails with a foreign key error. The module deletes the
inheriting views first, deepest first, so the deletion works from the interface
or from a script without deleting views through SQL.
