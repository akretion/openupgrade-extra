import setuptools

with open('VERSION.txt', 'r') as f:
    version = f.read().strip()

setuptools.setup(
    name="odoo-addons-akretion-openupgrade-extra",
    description="Meta package for akretion-openupgrade-extra Odoo addons",
    version=version,
    install_requires=[
        'odoo-addon-openupgrade_extra>=15.0dev,<15.1dev',
    ],
    classifiers=[
        'Programming Language :: Python',
        'Framework :: Odoo',
        'Framework :: Odoo :: 15.0',
    ]
)
