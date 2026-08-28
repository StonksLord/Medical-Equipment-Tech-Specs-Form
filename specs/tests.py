"""
Regression tests for the specification form.

These guard the contract between the templates, spec_form.js and the views:
every field the views read must still be present in the rendered form, and a
full create / edit / draft / export / delete cycle must round-trip.
"""

import json
import re

from django.test import TestCase
from django.urls import reverse

from specs.models import Specification

# Every control the views read out of request.POST.
EXPECTED_FIELDS = [
    # General information
    'umdns_number', 'umdns_term', 'total_quantity', 'location_quantity',
    'description', 'general_remarks',
    # Device information
    'manufacturer_name', 'brand', 'model_name', 'country_of_manufacture',
    'year_first_production', 'expected_eol', 'brochure', 'instruction_for_use',
    'model_picture', 'device_remarks',
    # Regulatory toggles
    'has_mda', 'mda_license', 'has_fda', 'fda_clearance', 'has_nea',
    'nea_standards', 'has_moh', 'moh_guidelines', 'has_auth_letter', 'auth_letter',
    # Components / physical
    'cleaning_instruction', 'product_demo_available', 'device_dimension',
    'device_weight', 'clinical_remarks', 'accessories_remarks',
    'startup_consumables_remarks',
    # IT requirements
    'has_it_requirements', 'has_interface_system', 'interface_system',
    'has_dicom', 'dicom', 'has_networking', 'networking', 'has_middleware',
    'middleware', 'has_comm_protocol', 'comm_protocol', 'has_data_port',
    'data_port', 'has_upgradeable', 'upgradeable', 'has_remote_support',
    'remote_support', 'it_requirements_remarks',
    # Cybersecurity
    'has_software_version', 'software_version', 'has_antivirus', 'antivirus',
    'has_mds2', 'mds2', 'has_deactivation', 'deactivation',
    'has_security_measures', 'security_measures',
    # AI capabilities
    'has_ai_capabilities', 'has_ai_capability_field', 'ai_capability_field',
    'has_ai_intended_use', 'ai_intended_use', 'has_ai_patient_impact',
    'ai_patient_impact', 'has_ai_risk_classification', 'ai_risk_classification',
    'has_ai_embedded', 'ai_embedded', 'ai_capabilities_remarks',
    # Medical gases
    'has_medical_gases', 'medical_gases_remarks',
]

# Priority selectors posted alongside the fields above.
EXPECTED_PRIORITY_FIELDS = [
    'manufacturer_name', 'brand', 'model_name', 'country_of_manufacture',
    'year_first_production', 'expected_eol', 'brochure', 'instruction_for_use',
    'model_picture', 'device_remarks', 'mda_license', 'fda_clearance',
    'nea_standards', 'moh_guidelines', 'auth_letter', 'cleaning_instruction',
    'product_demo_available', 'device_dimension', 'device_weight',
    'interface_system', 'dicom', 'networking', 'middleware', 'comm_protocol',
    'data_port', 'upgradeable', 'remote_support', 'software_version',
    'antivirus', 'mds2', 'deactivation', 'security_measures',
    'ai_capability_field', 'ai_intended_use', 'ai_patient_impact',
    'ai_risk_classification', 'ai_embedded',
]

# Ids that spec_form.js and comparison_panel.js bind to.
EXPECTED_IDS = [
    'backToListBtn', 'submitBtn', 'saveDraftBtn', 'unsavedChangesModal',
    'leaveWithoutSaving', 'saveAndLeave', 'draftSavedToast',
    'customFieldsContainer', 'addCustomField', 'clinicalFieldsContainer',
    'addClinicalField', 'accessoriesFieldsContainer', 'addAccessoriesField',
    'startupFieldsContainer', 'addStartupField', 'componentsContainer',
    'addComponent', 'medicalGasesFieldsContainer', 'addMedicalGasField',
    'itRequirementsBlock', 'itRequirementsToggle', 'cybersecurityBlock',
    'aiCapabilitiesToggle', 'aiCapabilitiesBlock', 'medicalGasesToggle',
    'medicalGasesBlock', 'comparisonPanel', 'comparisonToggle', 'resizeHandle',
    'closeComparison', 'compTableHeader', 'compTableBody', 'addCompRow',
    'addCompColumn', 'clearComparison',
    # Toggle blocks and their inputs
    'mdaToggle', 'mdaBlock', 'mdaInput', 'fdaToggle', 'fdaBlock', 'fdaInput',
    'neaToggle', 'neaBlock', 'neaInput', 'mohToggle', 'mohBlock', 'mohInput',
    'authToggle', 'authBlock', 'authInput',
    'interfaceSystemToggle', 'interfaceSystemBlock', 'interfaceSystemInput',
    'dicomToggle', 'dicomBlock', 'dicomInput',
    'networkingToggle', 'networkingBlock', 'networkingInput',
    'middlewareToggle', 'middlewareBlock', 'middlewareInput',
    'commProtocolToggle', 'commProtocolBlock', 'commProtocolInput',
    'dataPortToggle', 'dataPortBlock', 'dataPortInput',
    'upgradeableToggle', 'upgradeableBlock', 'upgradeableInput',
    'remoteSupportToggle', 'remoteSupportBlock', 'remoteSupportInput',
    'softwareVersionToggle', 'softwareVersionBlock', 'softwareVersionInput',
    'antivirusToggle', 'antivirusBlock', 'antivirusInput',
    'mds2Toggle', 'mds2Block', 'mds2Input',
    'deactivationToggle', 'deactivationBlock', 'deactivationInput',
    'securityMeasuresToggle', 'securityMeasuresBlock', 'securityMeasuresInput',
    'aiCapabilityFieldToggle', 'aiCapabilityFieldBlock', 'aiCapabilityFieldInput',
    'aiIntendedUseToggle', 'aiIntendedUseBlock', 'aiIntendedUseInput',
    'aiPatientImpactToggle', 'aiPatientImpactBlock', 'aiPatientImpactInput',
    'aiRiskClassificationToggle', 'aiRiskClassificationBlock', 'aiRiskClassificationInput',
    'aiEmbeddedToggle', 'aiEmbeddedBlock', 'aiEmbeddedInput',
]


def full_payload(**overrides):
    """A POST body equivalent to what the browser submits."""
    payload = {
        'umdns_number': '12345',
        'umdns_term': 'Ventilator, Intensive Care',
        'total_quantity': '4',
        'location_quantity': 'ICU: 4',
        'description': 'Intensive care ventilator.',
        'general_remarks': 'General remark.',
        'manufacturer_name': 'Acme Medical',
        'brand': 'Acme',
        'model_name': 'A-100',
        'country_of_manufacture': 'Japan',
        'year_first_production': '2021',
        'expected_eol': '2035',
        'brochure': 'Brochure in English',
        'instruction_for_use': 'IFU in English',
        'model_picture': 'picture.png',
        'device_remarks': 'Device remark.',
        'has_mda': 'on',
        'mda_license': 'MDA-1',
        'has_fda': 'on',
        'fda_clearance': 'FDA-1',
        'has_nea': 'on',
        'nea_standards': 'NEA-1',
        'has_moh': 'on',
        'moh_guidelines': 'MOH-1',
        'has_auth_letter': 'on',
        'auth_letter': 'LOA-1',
        'cleaning_instruction': 'Wipe down',
        'product_demo_available': '14 days notice',
        'device_dimension': '100x50x150 cm',
        'device_weight': '50 kg',
        'clinical_remarks': 'Clinical remark.',
        'accessories_remarks': 'Accessory remark.',
        'startup_consumables_remarks': 'Consumable remark.',
        # IT requirements
        'has_it_requirements': 'on',
        'has_interface_system': 'on', 'interface_system': 'HIS',
        'has_dicom': 'on', 'dicom': 'DICOM 3.0',
        'has_networking': 'on', 'networking': 'LAN',
        'has_middleware': 'on', 'middleware': 'Middleware X',
        'has_comm_protocol': 'on', 'comm_protocol': 'HL7',
        'has_data_port': 'on', 'data_port': 'USB',
        'has_upgradeable': 'on', 'upgradeable': 'Yes',
        'has_remote_support': 'on', 'remote_support': 'Yes',
        'it_requirements_remarks': 'IT remark.',
        # Cybersecurity
        'has_software_version': 'on', 'software_version': 'v2.1',
        'has_antivirus': 'on', 'antivirus': 'Included',
        'has_mds2': 'on', 'mds2': 'Provided',
        'has_deactivation': 'on', 'deactivation': 'Supported',
        'has_security_measures': 'on', 'security_measures': 'Encrypted at rest',
        # AI
        'has_ai_capabilities': 'on',
        'has_ai_capability_field': 'on', 'ai_capability_field': 'Yes',
        'has_ai_intended_use': 'on', 'ai_intended_use': 'Workflow automation',
        'has_ai_patient_impact': 'on', 'ai_patient_impact': 'Low',
        'has_ai_risk_classification': 'on', 'ai_risk_classification': 'Low risk',
        'has_ai_embedded': 'on', 'ai_embedded': 'Embedded',
        'ai_capabilities_remarks': 'AI remark.',
        # Medical gases
        'has_medical_gases': 'on',
        'medical_gases_remarks': 'Gas remark.',
        # JSON payloads injected by spec_form.js
        'custom_fields': json.dumps([
            {'name': 'Warranty', 'value': '3 years', 'priority': 'required'}]),
        'clinical_applications': json.dumps([
            {'name': 'Adult ICU', 'value': 'Required', 'priority': 'preferred'}]),
        'accessories_required': json.dumps([
            {'name': 'Trolley', 'value': '1 per unit', 'priority': 'required'}]),
        'startup_consumables': json.dumps([
            {'name': 'Circuits', 'value': '10 sets', 'priority': 'not_specified'}]),
        'components_data': json.dumps([{
            'name': 'Main Unit',
            'description': 'Base ventilator',
            'namePriority': 'required',
            'descriptionPriority': 'preferred',
            'subcomponents': [{
                'name': 'Display',
                'description': '15 inch touchscreen',
                'namePriority': 'preferred',
                'descriptionPriority': 'required',
                'subsubcomponents': [{
                    'name': 'Panel',
                    'description': 'Anti-glare',
                    'namePriority': 'not_specified',
                    'descriptionPriority': 'not_specified',
                }],
            }],
        }]),
        'medical_gases': json.dumps([
            {'name': 'Oxygen', 'value': '4 outlets', 'priority': 'required'}]),
        'comparison_table_data': json.dumps({
            'headers': ['Specification', 'Model A'],
            'rows': [['Weight', '50 kg']],
        }),
    }
    for name in EXPECTED_PRIORITY_FIELDS:
        payload[f'priority_{name}'] = 'required'
    payload.update(overrides)
    return payload


class FormContractTests(TestCase):
    """The rendered form must still expose every hook the app depends on."""

    def test_create_form_exposes_all_controls(self):
        html = self.client.get(reverse('spec_form_page1')).content.decode()

        names = set(re.findall(r'name="([^"]+)"', html))
        for field in EXPECTED_FIELDS:
            self.assertIn(field, names, f'missing form field: {field}')
        for field in EXPECTED_PRIORITY_FIELDS:
            self.assertIn(f'priority_{field}', names,
                          f'missing priority selector: priority_{field}')

        ids = set(re.findall(r'id="([^"]+)"', html))
        for element_id in EXPECTED_IDS:
            self.assertIn(element_id, ids, f'missing element id: {element_id}')

        # Hooks the priority colour-coding script queries for.
        self.assertIn('class="f-select f-select--mini priority-selector"', html)
        self.assertIn('priority-field', html)

    def test_edit_form_exposes_all_controls(self):
        spec = Specification.objects.create(
            umdns_number=1, umdns_term='Term', total_quantity=1,
            location_quantity='A', description='D')
        html = self.client.get(
            reverse('spec_form_page1_edit', args=[spec.pk])).content.decode()

        names = set(re.findall(r'name="([^"]+)"', html))
        for field in EXPECTED_FIELDS:
            self.assertIn(field, names, f'missing form field: {field}')


class SpecificationLifecycleTests(TestCase):
    """Create, edit, draft, export and delete must all round-trip."""

    def test_create_persists_every_section(self):
        response = self.client.post(reverse('spec_form_page1'), full_payload())
        self.assertEqual(response.status_code, 302)

        spec = Specification.objects.get()
        self.assertEqual(spec.umdns_number, 12345)
        self.assertEqual(spec.umdns_term, 'Ventilator, Intensive Care')
        self.assertEqual(spec.total_quantity, 4)
        self.assertEqual(spec.manufacturer_name, 'Acme Medical')
        self.assertEqual(spec.country_of_manufacture, 'Japan')
        self.assertFalse(spec.is_draft)

        # Toggled sections
        self.assertTrue(spec.has_mda and spec.has_fda and spec.has_nea)
        self.assertTrue(spec.has_moh and spec.has_auth_letter)
        self.assertTrue(spec.has_it_requirements and spec.has_cybersecurity)
        self.assertTrue(spec.has_ai_capabilities and spec.has_medical_gases)
        self.assertEqual(spec.comm_protocol, 'HL7')
        self.assertEqual(spec.security_measures, 'Encrypted at rest')

        # JSON structures
        self.assertEqual(spec.custom_fields[0]['name'], 'Warranty')
        self.assertEqual(spec.clinical_applications[0]['priority'], 'preferred')
        self.assertEqual(spec.accessories_required[0]['name'], 'Trolley')
        self.assertEqual(spec.startup_consumables[0]['value'], '10 sets')
        self.assertEqual(spec.medical_gases[0]['name'], 'Oxygen')
        self.assertEqual(
            spec.components[0]['subcomponents'][0]['subsubcomponents'][0]['name'],
            'Panel')
        self.assertEqual(spec.comparison_table_data['rows'][0][1], '50 kg')

        # Priorities
        self.assertEqual(spec.field_priorities['manufacturer_name'], 'required')
        self.assertEqual(spec.field_priorities['comm_protocol'], 'required')

    def test_view_page_renders_saved_values(self):
        self.client.post(reverse('spec_form_page1'), full_payload())
        spec = Specification.objects.get()

        html = self.client.get(
            reverse('view_spec', args=[spec.pk])).content.decode()

        self.assertIn('Acme Medical', html)
        self.assertIn('Warranty', html)          # custom field
        self.assertIn('Adult ICU', html)         # clinical application
        self.assertIn('Panel', html)             # third-level component
        self.assertIn('Oxygen', html)            # medical gas
        self.assertIn('HL7', html)               # nested IT field
        self.assertIn('priority-badge', html)    # priority rendering

    def test_edit_updates_values(self):
        self.client.post(reverse('spec_form_page1'), full_payload())
        spec = Specification.objects.get()

        response = self.client.post(
            reverse('spec_form_page1_edit', args=[spec.pk]),
            full_payload(brand='Updated Brand', umdns_term='Updated Term'))
        self.assertEqual(response.status_code, 302)

        spec.refresh_from_db()
        self.assertEqual(spec.brand, 'Updated Brand')
        self.assertEqual(spec.umdns_term, 'Updated Term')
        self.assertFalse(spec.is_draft)

    def test_draft_save_keeps_dynamic_sections(self):
        response = self.client.post(
            reverse('spec_form_page1'), full_payload(is_draft='true'))
        self.assertEqual(response.status_code, 302)

        spec = Specification.objects.get()
        self.assertTrue(spec.is_draft)
        self.assertIsNotNone(spec.draft_saved_at)
        self.assertEqual(spec.medical_gases[0]['name'], 'Oxygen')

    def test_draft_filter_and_search(self):
        self.client.post(reverse('spec_form_page1'), full_payload(is_draft='true'))

        listing = self.client.get(reverse('spec_list')).content.decode()
        self.assertIn('Ventilator, Intensive Care', listing)

        drafts = self.client.get(
            reverse('spec_list'), {'drafts': 'true'}).content.decode()
        self.assertIn('Ventilator, Intensive Care', drafts)

        miss = self.client.get(
            reverse('spec_list'), {'q': 'nothing-matches'}).content.decode()
        self.assertNotIn('Ventilator, Intensive Care', miss)

    def test_export_returns_spreadsheet(self):
        self.client.post(reverse('spec_form_page1'), full_payload())
        spec = Specification.objects.get()

        response = self.client.get(
            reverse('export_spec_to_excel', args=[spec.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertIn('spreadsheetml', response['Content-Type'])

    def test_history_and_delete(self):
        self.client.post(reverse('spec_form_page1'), full_payload())
        spec = Specification.objects.get()

        history = self.client.get(reverse('spec_history', args=[spec.pk]))
        self.assertEqual(history.status_code, 200)

        version = spec.history.all().first()
        detail = self.client.get(
            reverse('view_version', args=[spec.pk, version.history_id]))
        self.assertEqual(detail.status_code, 200)

        self.client.post(reverse('delete_spec', args=[spec.pk]))
        self.assertEqual(Specification.objects.count(), 0)


class InjectedDataTests(TestCase):
    """
    Saved JSON reaches the page through json_script, never interpolated into a
    script block. Interpolating a JSONField emits Python repr (None, True,
    single quotes), which is a syntax error in JavaScript and takes the whole
    inline block down with it.
    """

    def test_edit_page_emits_parseable_json(self):
        spec = Specification.objects.create(
            umdns_number=1, umdns_term='Term', total_quantity=1,
            location_quantity='A', description='D',
            custom_fields=[{
                'name': "Manufacturer's warranty </script><script>bad()</script>",
                'value': '5 years',
                'note': None,
                'active': True,
            }],
            comparison_table_data={'headers': ['Specification'], 'rows': []},
        )
        html = self.client.get(
            reverse('spec_form_page1_edit', args=[spec.pk])).content.decode()

        blocks = dict(re.findall(
            r'<script id="(data-[\w-]+)" type="application/json">(.*?)</script>',
            html, re.S))
        self.assertIn('data-custom-fields', blocks)

        payload = json.loads(blocks['data-custom-fields'])
        self.assertEqual(payload[0]['note'], None)
        self.assertEqual(payload[0]['active'], True)
        self.assertIn("Manufacturer's warranty", payload[0]['name'])

        # The closing tag must be escaped so it cannot break out of the block.
        self.assertNotIn('</script><script>bad()', blocks['data-custom-fields'])

        # And no payload may be interpolated straight into a script assignment.
        self.assertNotRegex(html, r'window\.existing\w+ = [\[{]')


class RegisterFilterTests(TestCase):
    """Search, draft filter, ordering and paging must not cancel each other."""

    @staticmethod
    def _make(n, **kwargs):
        kwargs.setdefault('umdns_term', f'Term {n:03d}')
        return Specification.objects.create(
            umdns_number=n, total_quantity=1,
            location_quantity='A', description='D', **kwargs)

    def test_search_and_draft_filter_are_submitted_together(self):
        html = self.client.get(
            reverse('spec_list'), {'q': 'pump', 'drafts': 'true'}).content.decode()

        # One GET form carries both, so neither drops the other.
        self.assertIn('value="pump"', html)
        self.assertIn('name="drafts"', html)
        self.assertIn('name="sort"', html)
        self.assertIn('name="dir"', html)

    def test_draft_filter_keeps_the_search_term(self):
        self._make(1, umdns_term='Ventilator', is_draft=True)
        self._make(2, umdns_term='Infusion Pump', is_draft=True)

        html = self.client.get(
            reverse('spec_list'),
            {'q': 'Ventilator', 'drafts': 'true'}).content.decode()
        self.assertIn('Ventilator', html)
        self.assertNotIn('Infusion Pump', html)

    def test_sorting_orders_both_ways(self):
        for n in (3, 1, 2):
            self._make(n)

        def terms(params):
            html = self.client.get(reverse('spec_list'), params).content.decode()
            return re.findall(r'Term (\d{3})', html)

        self.assertEqual(terms({'sort': 'umdns_term', 'dir': 'asc'}),
                         ['001', '002', '003'])
        self.assertEqual(terms({'sort': 'umdns_term', 'dir': 'desc'}),
                         ['003', '002', '001'])

    def test_unknown_sort_parameters_fall_back(self):
        self._make(1)
        response = self.client.get(
            reverse('spec_list'),
            {'sort': 'umdns_term); DROP TABLE', 'dir': 'sideways'})
        self.assertEqual(response.status_code, 200)

    def test_paging_splits_records_without_repeating_any(self):
        for n in range(1, 31):
            self._make(n)

        first = self.client.get(reverse('spec_list')).content.decode()
        second = self.client.get(reverse('spec_list'), {'page': '2'}).content.decode()

        page_one = re.findall(r'Term (\d{3})', first)
        page_two = re.findall(r'Term (\d{3})', second)

        self.assertEqual(len(page_one), 25)
        self.assertEqual(len(page_two), 5)
        self.assertEqual(set(page_one) & set(page_two), set())
        self.assertEqual(len(set(page_one) | set(page_two)), 30)

    def test_out_of_range_page_still_renders(self):
        self._make(1)
        for page in ('999', 'not-a-number'):
            response = self.client.get(reverse('spec_list'), {'page': page})
            self.assertEqual(response.status_code, 200)


class HiddenRequiredFieldTests(TestCase):
    """
    A required control inside a collapsed block blocks submission with a
    console-only error, so the Submit button looks dead. The form ships the
    script that strips `required` while a block is hidden; this guards the
    markup contract that script relies on.
    """

    def test_optional_blocks_are_addressable_by_convention(self):
        html = self.client.get(reverse('spec_form_page1')).content.decode()
        ids = set(re.findall(r'id="([\w-]+)"', html))

        toggles = {i for i in ids if i.endswith('Toggle')}
        # comparisonToggle opens the comparison panel, it has no block.
        toggles.discard('comparisonToggle')

        for toggle in toggles:
            block = toggle[:-len('Toggle')] + 'Block'
            self.assertIn(block, ids,
                          f'{toggle} has no matching {block}; the visibility '
                          f'script pairs them by name')

    def test_optional_blocks_stay_hidden_by_default(self):
        html = self.client.get(reverse('spec_form_page1')).content.decode()
        self.assertIn('optional-field', html)
        self.assertIn('optional-section', html)
