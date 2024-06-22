from odoo import models, fields , api
from odoo.exceptions import ValidationError, UserError

class DentalRole(models.Model):
    _name = "dental.role"
    _description = "Rôles"

    name = fields.Char(string="Rôle", required=True)
    doctor_serial = fields.One2many('hospital.doctor', 'role')

    @api.constrains('name')
    def _check_characters_only(self):
        for record in self:
            fields_to_check = [record.name]
            for field_value in fields_to_check:
                if field_value and not field_value.isalpha():
                    raise ValidationError("Les champs ne peuvent contenir que des caractères alphabétiques.")
    total_doctors = fields.Integer(string="Num. totale des docteurs", compute='_compute_total_doctors')

    @api.depends('doctor_serial')
    def _compute_total_doctors(self):
        for role in self:
            role.total_doctors = len(role.doctor_serial)
