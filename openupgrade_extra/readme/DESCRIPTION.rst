This technical module is loaded through ``server_wide_modules``, like
``openupgrade_framework``, and does not need to be installed on a database.

Loading the data of a module restores the views it defines, but Odoo never
writes the ``active`` field of a view unless the data declares it. A view
deactivated from the interface, or by the data of another module, therefore
stays deactivated forever, even once its XML has been fixed.

This module reactivates such a view when the data of its module is loaded, and
keeps the views whose own data declares ``active`` untouched.
