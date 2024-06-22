from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from datetime import datetime, timedelta



class Appointment(models.Model):
    _name = 'dental.appointment'
    _description = 'Rendez-vous'
    _order = "id desc"
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'patient_id'


    appointment_serial = fields.Char(required=True, copy=False, readonly=True,
                       default=lambda self: _('Nouveau rendez-vous'))
    patient_id = fields.Many2one("patient.patient", string='Fiche patient', required=True)

    #3 way filters for the box
    box_id = fields.Many2one(
        "box.box",
        string='Box',
        domain="[('is_active', '=', 'active'), ('is_used', '=', 'vacant')]"
    )

    medical_acts = fields.Selection([
        ('consultation', '[CD] Consultation'),
        ('couronne_pédodontique_préformée', '[DCH040010] Couronne pédodontique préformée'),
        ('resine_de_scellement_des_puits_et_fissures', '[DCH040020] Resine de scellement des puits et fissures'),
        ('application_topique_de_fluor_par_goutière_préfabriquée', '[DCH040030] Application topique de fluor par goutière préfabriquée'),
        ('application_topique_de_fluor_par_goutière_thermoformée', '[DCH040040] Application topique de fluor par goutière thermoformée'),
        ('empreinte_pour_appareillage', '[DCH040050] Empreinte pour appareillage')
    ], string='Actes Médicaux:', required=True, default="consultation")

    description = fields.Text()
    note = fields.Text()
    color = fields.Integer('Color', compute='_compute_color')

    #4 phases of a consultation
    status = fields.Selection([
        ('prévu', 'Prévu'),
        ('confirmée', 'Confirmée'),
        ('consultation', 'Consultation'),
        ('validée', 'Validée')
    ], string='état', default='prévu', required=True, tracking=True, group_expand="_group_expand_status")
    appointment_date = fields.Datetime(string='Début consultation', default=fields.datetime.now(), tracking=True)
    appointment_length = fields.Selection([
        ('15 minutes', '15 Minutes'),
        ('30 minutes', '30 Minutes'),
        ('45 minutes', '45 Minutes'),
        ('1 heure', '1 Heure'),
        ('2 heures', '2 Heures')
    ], string='Longueur', default='15 minutes', tracking=True)
    checkup_date = fields.Datetime(string='Fin consultation', compute='_compute_checkup_date', store=True, tracking=True)
    #filters for the doctor and intern fields
    appointed_doctor_id = fields.Many2one("hospital.doctor", string="Doctor name",
                                          domain="[('role', '=', 'enseignant')]")
    appointed_intern_id = fields.Many2one("hospital.doctor", string="Intern name",
                                          domain="[('role', '=', 'interne')]")

    #group by function to allow it to show the group by in accordance to status
    def _group_expand_status(self, states, domain, order):
        return [key for key, val in type(self).status.selection]

    @api.model
    def create(self, vals):
        if vals.get('appointment_serial', _('Nouveau rendez-vous')) == _('Nouveau rendez-vous'):
            vals['appointment_serial'] = self.env['ir.sequence'].next_by_code('appointment.sequence') or _('Nouveau rendez-vous')
        res = super(Appointment, self).create(vals)
        return res

    # if the appoitment is new a note would be added
    @api.onchange('patient_id')
    def _change_appointment_note(self):
        if self.patient_id:
            if not self.note:
                self.note = "Nouveau patient"
        else:
            self.note = ""

    @api.depends('status', 'medical_acts')
    def _compute_color(self):
        """Compute Color value based on the value of status and medical_acts"""
        for record in self:
            if record.medical_acts == 'consultation':
                # If medical act is 'Consultation', override color to blue
                record.color = 5
            elif record.status == 'prévu':
                # If status is 'prévu', set color to red
                record.color = 1
            elif record.status == 'confirmée':
                # If status is 'confirmée', set color to orange
                record.color = 3
            elif record.status == 'consultation':
                # If status is 'consultation', set color to green
                record.color = 10
            else:
                # For any other case, set color to default (black or any other color code)
                record.color = 0

    @api.depends('appointment_date', 'appointment_length')
    def _compute_checkup_date(self):
        for record in self:
            appointment_date = fields.Datetime.from_string(record.appointment_date)
            if record.appointment_length == '15 minutes':
                checkup_date = appointment_date + timedelta(minutes=15)
            elif record.appointment_length == '30 minutes':
                checkup_date = appointment_date + timedelta(minutes=30)
            elif record.appointment_length == '45 minutes':
                checkup_date = appointment_date + timedelta(minutes=45)
            elif record.appointment_length == '1 heure':
                checkup_date = appointment_date + timedelta(minutes=60)
            elif record.appointment_length == '2 heures':
                checkup_date = appointment_date + timedelta(minutes=120)
            else:
                # Default to 15 minutes
                checkup_date = appointment_date + timedelta(minutes=15)

            record.checkup_date = checkup_date


    @api.onchange('status')
    def onchange_status(self):
        if self._origin.status and self.status:
            # Define the allowed transitions
            allowed_transitions = {
                'prévu': ['confirmée'],
                'confirmée': ['consultation'],
                'consultation': ['validée'],
                'validée': [],
            }
            # Check if the new status is allowed based on the current status
            if self.status not in allowed_transitions.get(self._origin.status, []):
                raise UserError("Vous ne pouvez pas reculer ou sauter les états!")
            # Check if the user belongs to 'group_receptionniste' and restrict the status change accordingly
            if self.env.user.has_group('service_pedodontie.group_receptionniste'):
                if self.status != 'confirmée':
                    raise UserError("Vous n'êtes pas autorisé à changer le statut à autre chose que 'confirmée'.")
            if self.env.user.has_group('service_pedodontie.group_interne'):
                if self.status != 'consultation':
                    raise UserError("Vous n'êtes pas autorisé à changer le statut à autre chose que 'consultation'.")

    @api.onchange('medical_acts')
    def _onchange_medical_acts(self):
        if self.medical_acts:
            return {
                'domain': {
                    'box_id': [('is_active', '=', 'active'),
                               ('is_used', '=', 'vacant'),
                               (self.medical_acts, '=', True)]
                }
            }
        else:
            return {
                'domain': {
                    'box_id': [('is_active', '=', 'active'), ('is_used', '=', 'vacant')]
                }
            }

    @api.model
    def save_and_close(self, vals):
        """Save the appointment with provided values and close the form."""
        # Your save logic here
        self.write(vals)
        return {'type': 'ir.actions.act_window_close'}





