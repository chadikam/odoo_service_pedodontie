from odoo import api, fields, models, _
from odoo.exceptions import ValidationError, UserError
import re
class Box(models.Model):
    _name = "box.box"
    _inherit = ['mail.thread']
    _rec_name = "box_name"

    box_name = fields.Char(string='Box', compute='_compute_box_name', readonly=True)
    bloc = fields.Selection(
        [('box consultation', 'Box consultation'), ('box A', 'Box A'), ('box B', 'Box B'), ('box', 'Box')],
        string='Nom du box',
        tracking=True,
        required=True,
        default='box',
        group_expand="_group_expand_bloc"
    )
    color = fields.Integer('Color', compute='_compute_color')
    box_number = fields.Char(string='Numéro de box', required=True)
    @api.constrains('box_number')
    def _check_contact_number(self):
        for record in self:
            if record.box_number:
                # Check if the contact_number contains only digits and has a length of 8
                if not re.match("^[0-9]{2}$", record.box_number):
                    raise ValidationError("Le numéro du box ne peut contenir que des chiffres.")
    is_active = fields.Selection(
        [('active', 'Active'), ('en panne', 'En panne')],
        string='Active',
        default='active',
        tracking=True,
        required=True
    )
    is_used = fields.Selection(
        [('occupé', 'Occupé'), ('vacant', 'Vacant')],
        string='Status',
        default='vacant',
        compute='_compute_is_used',
        store=True
    )
    used_by = fields.Char(string='Utilisé par', readonly=True, compute='_compute_used_by')
    #tracks if the box is used in an appointment field
    appointment_ids = fields.One2many(
        'dental.appointment',
        'box_id',
    )
    consultation = fields.Boolean(tracking=True, default=True)
    couronne_pédodontique_préformée = fields.Boolean(tracking=True, default=True)
    resine_de_scellement_des_puits_et_fissures = fields.Boolean(tracking=True, default=True)
    application_topique_de_fluor_par_goutière_préfabriquée = fields.Boolean(tracking=True, default=True)
    application_topique_de_fluor_par_goutière_thermoformée = fields.Boolean(tracking=True, default=True)
    empreinte_pour_appareillage = fields.Boolean(tracking=True, default=True)

    def _group_expand_bloc(self, states, domain, order):
        return [key for key, val in type(self).bloc.selection]

    @api.depends('appointment_ids.status')
    def _compute_is_used(self):
        for box in self:
            appointments = box.appointment_ids.filtered(lambda r: r.status == 'consultation')
            box.is_used = 'occupé' if appointments else 'vacant'

    @api.depends('is_used', 'appointment_ids.appointed_doctor_id.partner_id', 'appointment_ids.appointed_intern_id.partner_id')
    def _compute_used_by(self):
        for box in self:
            if box.is_used == 'occupé':
                current_appointments = box.appointment_ids.filtered(lambda r: r.status == 'consultation')
                doctors = current_appointments.mapped('appointed_doctor_id.partner_id.name')
                interns = current_appointments.mapped('appointed_intern_id.partner_id.name')
                usedby = ', '.join(filter(None, doctors + interns))
                box.used_by = usedby
            else:
                box.used_by = ''

    @api.depends('bloc', 'box_number')
    def _compute_box_name(self):
        for record in self:
            if record.bloc and record.box_number:
                record.box_name = f"{record.bloc} {record.box_number}"
            else:
                record.box_name = ""

    @api.depends('is_active', 'is_used')
    def _compute_color(self):
        """Compute Color value based on the values of is_active and is_used"""
        for record in self:
            if record.is_active == 'en panne':
                record.color = 1  # Set color to 1 if is_active is 'No'
            elif record.is_used == 'occupé':
                record.color = 10  # Set color to 2 if is_used is 'Occupé'
            else:
                record.color = 3  # Set default color to 3 (orange) for other cases

    @api.model
    def save_and_close(self, vals):
        """Save the appointment with provided values and close the form."""
        # Your save logic here
        self.write(vals)
        return {'type': 'ir.actions.act_window_close'}
