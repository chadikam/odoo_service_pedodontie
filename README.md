# Service OPP (service_pedodontie)

Service OPP is an Odoo module that centralizes pediatric dental care (odontologie pédiatrique) and prevention workflows for clinics and outreach programs. It exposes patient, appointment, doctor, box, department, dashboard, and waiting list models plus the associated reporting, security, and portal assets listed in the manifest.

## Highlights
- Full patient management with enforced numeric identifiers, phone validation, and computed full names/age that stay in sync with births and appointments.
- Appointment relationship tracking so every patient record shows the total number of related rendez-vous and lists upcoming bookings directly in the patient form.
- Dashboard/login screens, boards, waiting lists, and static chatter camera assets that augment the backend experience.
- Report templates for patient summaries plus security and data fixtures that bootstrap the module out of the box.

## Requirements
- Odoo base environment with the following modules available: `base`, `portal`, `utm`, `mail`, `l10n_co`, `hr_holidays`, `board`.

## Installation
1. Copy `service_pedodontie` into your custom addons directory.
2. Restart your Odoo server and update the Apps list.
3. Install **Service OPP** (`service_pedodontie`) from the Apps dashboard or via `odoo-bin -d <db> -i service_pedodontie`.
4. Ensure the portal, mail, and board modules are installed so the chatter and dashboard assets load correctly.

## Testing
- Run module-specific tests with Odoo's `--test-tags` option or by running the `tests/test_patient.py` suite with your preferred test runner to cover the patient validations.

## Assets & Data
- Static assets under `static/src` wire the chatter camera experience for the patient form.
- `data/data.xml` seeds lookups/parameters required by the module, while `security/security.xml` and `security/ir.model.access.csv` expose the appropriate access control rules.

## Development notes
- Patient constraints prevent non-alphabetic characters in contact fields, ensure 8-digit phone numbers, validate the carte soin number, and block duplicate central records via `patient_serial`.
- The patient form includes quick fields for tutor, address, carte soin, and computed totals for appointments, with an action button that triggers `save_and_close` for streamlined form work.
