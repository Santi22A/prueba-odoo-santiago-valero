# -*- coding: utf-8 -*-
{
    'name': 'IT Inventory Insumos',
    'summary': 'Control de insumos IT por sede con alertas de stock mínimo',
    'description': '''
        Módulo para registrar, controlar y auditar insumos de mantenimiento IT
        por sede: tóner, cables, repuestos, herramientas y otros.
        Incluye indicador visual de stock bajo y relación con proveedores.
    ''',
    'version': '16.0.1.0.0',
    'category': 'Inventory/Inventory',
    'author': 'Santiago Valero',
    'website': 'https://github.com/leannemhannahue/prueba-odoo-santiago-valero',
    'license': 'LGPL-3',
    'depends': ['base', 'mail'],
    'data': [
        'security/ir.model.access.csv',
        'views/it_inventory_insumo_views.xml',
        'views/menu_views.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}
