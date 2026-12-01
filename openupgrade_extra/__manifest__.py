# Copyright 2026 Akretion (http://www.akretion.com).
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

{
    "name": "OpenUpgrade Extra",
    "summary": "Reactivate a deactivated view when the data of its module is loaded",
    "version": "19.0.1.0.0",
    "development_status": "Beta",
    "category": "Technical",
    "website": "https://github.com/akretion/openupgrade-extra",
    "author": "Akretion",
    "license": "AGPL-3",
    "depends": ["base"],
    # Technical module loaded through server_wide_modules, it does not need
    # to be installed on a database (same approach as openupgrade_framework).
    "installable": True,
}
