# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError, UserError
import re

class Doctor(models.Model):
    _name = "hospital.doctor"
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = "Docteur"
    _rec_name = 'partner_id'

    doctor_serial = fields.Char(string="Fiche docteur", required=True, copy=False, readonly=True, index=True,
                                 default=lambda self: _("Fiche docteur"))
    @api.constrains('doctor_prenom','doctor_nom')
    def _check_characters_only(self):
        for record in self:
            fields_to_check = [record.doctor_prenom,record.doctor_nom]
            for field_value in fields_to_check:
                if field_value and not field_value.isalpha():
                    raise ValidationError("Les champs ne peuvent contenir que des caractères alphabétiques.")
    role = fields.Many2one('dental.role', string='Rôle', required=True)
    phone = fields.Char(string='Numéro de téléphone', tracking=True)

    @api.constrains('phone')
    def _check_contact_number(self):
        for record in self:
            if record.phone:
                # Check if the contact_number contains only digits and has a length of 8
                if not re.match("^[0-9]{8}$", record.phone):
                    raise ValidationError("Le numéro de téléphone doit contenir exactement 8 chiffres.")

    view_appointment_ids = fields.One2many(
        'dental.appointment',
        'appointed_doctor_id',
        string="Appointment Count",
        readonly=True,
    )
    view_appointment_ids1 = fields.One2many(
        'dental.appointment',
        'appointed_intern_id',
        string="Appointment Count",
        readonly=True,
    )
    total_appointments = fields.Integer(string='Num. Rendez-vous', compute='_compute_appointments')
    gender = fields.Selection([
        ('homme', 'Homme'),
        ('femme', 'Femme'),
    ], required=True, default='homme', tracking=True, string='Sexe')
    note = fields.Text(string='Description')
    image = fields.Binary(string="Image")
    partner_id = fields.Many2one('res.partner', string='Nom docteur', required=True)

    def _compute_appointments(self):
        for record in self:
            doctor_count = self.env['dental.appointment'].search_count([
                ('appointed_doctor_id', '=', record.id)
            ])
            intern_count = self.env['dental.appointment'].search_count([
                ('appointed_intern_id', '=', record.id)
            ])
            record.total_appointments = doctor_count + intern_count

    @api.model
    def create(self, vals):
        if vals.get('doctor_serial', _('Fiche docteur')) == _('Fiche docteur'):
            vals['doctor_serial'] = self.env['ir.sequence'].next_by_code('doctor.sequence') or _('Fiche docteur')
        res = super(Doctor, self).create(vals)
        return res

    def write(self, vals):
        if 'role' in vals:
            old_role = self.env['dental.role'].browse(self.role.id)
            old_role.total_doctors -= 1
            new_role = self.env['dental.role'].browse(vals['role'])
            new_role.total_doctors += 1
        return super(Doctor, self).write(vals)

    @api.model
    def save_and_close(self, vals):
        """Save the appointment with provided values and close the form."""
        # Your save logic here
        self.write(vals)
        return {'type': 'ir.actions.act_window_close'}