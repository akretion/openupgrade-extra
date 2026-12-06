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

Deleting a view that other views inherit from
=============================================

``inherit_id`` is declared ``ondelete='restrict'``, so deleting a view that
other views inherit from fails with a foreign key error. The module deletes the
inheriting views first, deepest first, so the deletion works from the interface
or from a script without deleting views through SQL.
