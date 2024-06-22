from odoo import api, fields, models, _
from odoo.exceptions import ValidationError, UserError
import re
from datetime import date, timedelta


class Patient(models.Model):
    _name = "patient.patient"
    _inherit = ['mail.thread']
    _rec_name = "patient_name"

    patient_serial = fields.Char('fiche centrale', required=True, index=True,store=True, Placeholder='Numéro de fiche centrale')

    @api.constrains('patient_serial')
    def _check_patient_serial(self):
        for record in self:
            if record.patient_serial and not record.patient_serial.isdigit():
                raise ValidationError("Le numéro de fiche centrale ne peut contenir que des chiffres.")

    patient_prenom = fields.Char('Prénom', required=True, help='Prénom')
    patient_nom = fields.Char('Nom', required=True, help='Nom')
    patient_name = fields.Char('Nom complet', compute='_compute_patient_name', store=True, readonly=True)
    tutor = fields.Char('Parents', Placeholder='parents')

    @api.constrains('patient_prenom', 'patient_nom', 'state', 'city', 'tutor')
    def _check_characters_only(self):
        for record in self:
            fields_to_check = [
                record.patient_prenom,
                record.patient_nom,
                record.state,
                record.city,
                record.tutor
            ]
            for field_value in fields_to_check:
                if field_value and not field_value.replace(" ", "").isalpha():
                    raise ValidationError("Les champs ne peuvent contenir que des caractères alphabétiques.")

    description = fields.Text('Details', help='Informations sur le patient')
    contact_number = fields.Char('Numéro de téléphone', tracking=True, help='Numéro de téléphone')
    @api.constrains('contact_number')
    def _check_contact_number(self):
        for record in self:
            if record.contact_number:
                # Check if the contact_number contains only digits and has a length of 8
                if not re.match("^[0-9]{8}$", record.contact_number):
                    raise ValidationError("Le numéro de téléphone doit contenir exactement 8 chiffres.")
    state = fields.Char(tracking=True, help='Adresse')
    city = fields.Char(tracking=True, help='Adresse')
    patient_appointment_ids = fields.One2many('dental.appointment', 'patient_id', string="Rendez-vous",
                                              readonly=True)
    total_appointments = fields.Integer(string='Num. des Rendez-vous', compute='_compute_appointments')
    date_of_birth = fields.Date('Date de naissance', default=date.today(), required=True)
    age = fields.Char('Âge' , compute="compute_age", store=True)
    gender = fields.Selection([
        ('homme', 'Homme'),
        ('femme', 'Femme'),
    ], required=True,string="Sexe", default='homme', tracking=True)
    carte_id = fields.Char('Numéro du carte soin')

    @api.constrains('carte_id')
    def _check_carte_id(self):
        for record in self:
            if record.carte_id:
                # Check if the carte_id contains only digits
                if not record.carte_id.isdigit():
                    raise ValidationError("Le numéro de la carte de soin ne peut contenir que des chiffres.")

    carte_soin = fields.Selection([
        ('payant', 'Payant'),
        ('carnet blanc', 'Carnet blanc'),
        ('carnet jaune', 'Carnet jaune'),
        ('CNAM (Hospitalier)', 'CNAM (Hospitalier)'),
        ('CNAM (Privée)', 'CNAM (Privée)'),
        ('CNAM (Remboursemant)', 'CNAM (Remboursemant)'),
    ], required=True, string="Type carte soin",default='payant', tracking=True , store=True)

     #function that automatically determines the age of the patient
    def _compute_appointments(self):
        for record in self:
            record.total_appointments = self.env['dental.appointment'].search_count(
                [('patient_id', '=', record.id)])

    @api.depends('date_of_birth')
    def compute_age(self):
        try:

            age = date.today() - self.date_of_birth
            age_in_years = age.days // 365.2425
            self.age = str(age_in_years) + " ans"
        except:
            pass

    @api.model
    def create(self, vals):

        # Check if a patient with the same name and date of birth already exists
        existing_patient = self.env['patient.patient'].search([('patient_serial', '=', vals.get('patient_serial')),
                                                               ])
        if existing_patient:
            raise ValidationError(_("Un patient avec le meme fiche centrale existe!"))

        res = super(Patient, self).create(vals)
        return res


    @api.depends('patient_prenom', 'patient_nom')
    def _compute_patient_name(self):
        """Compute the patient's full name based on first name and last name."""
        for record in self:
            if record.patient_prenom and record.patient_nom:
                record.patient_name = f"{record.patient_prenom} {record.patient_nom}"
            else:
                record.patient_name = ""

    @api.model
    def save_and_close(self, vals):
        """Save the appointment with provided values and close the form."""
        # Your save logic here
        self.write(vals)
        return {'type': 'ir.actions.act_window_close'}