# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class ItInventoryInsumo(models.Model):
    _name = 'it.inventory.insumo'
    _description = 'Insumo de mantenimiento IT'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'sede, categoria, name'

    name = fields.Char(
        string='Nombre del insumo',
        required=True,
        tracking=True,
        index=True,
    )
    categoria = fields.Selection(
        selection=[
            ('toner', 'Tóner'),
            ('cable', 'Cable'),
            ('repuesto', 'Repuesto'),
            ('herramienta', 'Herramienta'),
            ('otro', 'Otro'),
        ],
        string='Categoría',
        required=True,
        default='otro',
        tracking=True,
    )
    sede = fields.Selection(
        selection=[
            ('bogota_principal', 'Bogotá Principal'),
            ('sede_2', 'Sede 2'),
            ('san_martin', 'San Martin'),
            ('granada_cila', 'Granada CILA'),
        ],
        string='Sede',
        required=True,
        default='bogota_principal',
        tracking=True,
    )
    cantidad_stock = fields.Float(
        string='Cantidad en stock',
        required=True,
        default=0.0,
        tracking=True,
    )
    cantidad_minima = fields.Float(
        string='Cantidad mínima de alerta',
        required=True,
        default=0.0,
        tracking=True,
    )
    precio_unitario = fields.Monetary(
        string='Precio unitario',
        required=True,
        default=0.0,
        currency_field='currency_id',
        tracking=True,
    )
    proveedor_id = fields.Many2one(
        comodel_name='res.partner',
        string='Proveedor',
        domain=[('is_company', '=', True)],
        tracking=True,
    )
    currency_id = fields.Many2one(
        comodel_name='res.currency',
        string='Moneda',
        default=lambda self: self.env.company.currency_id,
        required=True,
    )
    stock_bajo = fields.Boolean(
        string='Stock bajo',
        compute='_compute_stock_bajo',
        store=True,
        index=True,
    )
    estado_stock = fields.Selection(
        selection=[('ok', 'Stock suficiente'), ('bajo', 'Stock bajo')],
        string='Estado',
        compute='_compute_stock_bajo',
        store=True,
    )

    @api.depends('cantidad_stock', 'cantidad_minima')
    def _compute_stock_bajo(self):
        for record in self:
            bajo = record.cantidad_stock < record.cantidad_minima
            record.stock_bajo = bajo
            record.estado_stock = 'bajo' if bajo else 'ok'

    @api.constrains('cantidad_stock', 'cantidad_minima', 'precio_unitario')
    def _check_non_negative_values(self):
        for record in self:
            if record.cantidad_stock < 0:
                raise ValidationError(_('La cantidad en stock no puede ser negativa.'))
            if record.cantidad_minima < 0:
                raise ValidationError(_('La cantidad mínima no puede ser negativa.'))
            if record.precio_unitario < 0:
                raise ValidationError(_('El precio unitario no puede ser negativo.'))
