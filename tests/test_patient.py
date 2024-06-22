import unittest
from odoo.addons.service_pedodontie.models.patient import Patient
from odoo.tests.common import TransactionCase
from datetime import date

class TestPatientModel(TransactionCase):

    def test_create_patient(self):
        """Test creating a new patient."""
        vals = {
            'patient_serial': '12345',
            'patient_prenom': 'John',
            'patient_nom': 'Doe',
            'date_of_birth': date(1990, 1, 1),
            'gender': 'homme'
        }
        # Create a new patient with the provided values
        new_patient = self.env['patient.patient'].create(vals)

        # Check if the new patient was created successfully
        self.assertTrue(new_patient, "Patient should be created successfully")

        # Check if the patient's full name is computed correctly
        expected_name = "John Doe"
        self.assertEqual(new_patient.patient_name, expected_name, "Patient's full name computation is incorrect")

        # Check if the patient's age is computed correctly
        expected_age = "34 ans"  # Assuming current date is 2024-01-01
        self.assertEqual(new_patient.age, expected_age, "Patient's age computation is incorrect")

    def test_compute_age(self):
        """Test computing patient age."""
        # Create a patient with a specific date of birth
        patient = Patient.create({'date_of_birth': date(1990, 1, 1)})

        # Manually set the current date for the test
        today_date = date(2024, 1, 1)

        # Set the current date and compute the age
        patient.date_of_birth = date(1990, 1, 1)
        patient.compute_age()

        # Check if the age is computed correctly
        expected_age = "34 ans"  # Assuming current date is 2024-01-01
        self.assertEqual(patient.age, expected_age, "Patient's age computation is incorrect")


if __name__ == '__main__':
    unittest.main()
