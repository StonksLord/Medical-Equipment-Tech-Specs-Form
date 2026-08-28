"""
Views for managing technical specifications for medical equipment.
Supports CRUD operations, draft saving, and dynamic field structures.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.db.models import Q
from django.utils import timezone
from django.contrib import messages
from django.core.paginator import Paginator
import logging

from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill

from .models import Specification
import json

logger = logging.getLogger(__name__)


def spec_form_page1(request, spec_id=None):
    spec = None
    if spec_id:
        spec = get_object_or_404(Specification, pk=spec_id)
    
    if request.method == 'POST':
        # Check if this is a draft save
        is_draft = request.POST.get('is_draft') == 'true'
        
        # Helper function to safely convert to int
        def safe_int(value, default=None):
            if value == '' or value is None:
                return default
            try:
                return int(value)
            except (ValueError, TypeError):
                return default
        
        # Parse JSON fields FIRST (before creating/updating spec)
        try:
            custom_fields = json.loads(request.POST.get('custom_fields', '[]'))
            clinical_applications = json.loads(request.POST.get('clinical_applications', '[]'))
            accessories_required = json.loads(request.POST.get('accessories_required', '[]'))
            startup_consumables = json.loads(request.POST.get('startup_consumables', '[]'))
            components = json.loads(request.POST.get('components_data', '[]'))
            medical_gases = json.loads(request.POST.get('medical_gases', '[]')) 
            
            # Parse comparison table data
            comparison_data_raw = request.POST.get('comparison_table_data', '{}')
            comparison_table_data = json.loads(comparison_data_raw) if comparison_data_raw else {}
                
        except json.JSONDecodeError as e:
            messages.error(request, f'Error parsing field data: {str(e)}')
            logger.warning('Could not parse posted field data: %s', e)
            return redirect('spec_form_page1')
        
        # Create or update specification
        if spec:
            # Update existing spec
            spec.umdns_number = safe_int(request.POST.get('umdns_number'), spec.umdns_number)
            spec.umdns_term = request.POST.get('umdns_term', spec.umdns_term)
            spec.total_quantity = safe_int(request.POST.get('total_quantity'), spec.total_quantity)
            spec.location_quantity = request.POST.get('location_quantity', spec.location_quantity)
            spec.description = request.POST.get('description', spec.description)
            spec.general_remarks = request.POST.get('general_remarks', '')
            spec.manufacturer_name = request.POST.get('manufacturer_name', spec.manufacturer_name)
            spec.brand = request.POST.get('brand', spec.brand)
            spec.model_name = request.POST.get('model_name', spec.model_name)
            spec.year_first_production = request.POST.get('year_first_production', spec.year_first_production)
            spec.expected_eol = request.POST.get('expected_eol', spec.expected_eol)
            spec.brochure = request.POST.get('brochure', spec.brochure)
            spec.instruction_for_use = request.POST.get('instruction_for_use', spec.instruction_for_use)
            spec.model_picture = request.POST.get('model_picture', '')
            spec.country_of_manufacture = request.POST.get('country_of_manufacture', '') 
            spec.device_remarks = request.POST.get('device_remarks', '')
            spec.cleaning_instruction = request.POST.get('cleaning_instruction', '')
            spec.product_demo_available = request.POST.get('product_demo_available', '')
            spec.device_dimension = request.POST.get('device_dimension', '')
            spec.device_weight = request.POST.get('device_weight', '')
            spec.clinical_remarks = request.POST.get('clinical_remarks', '')
            spec.accessories_remarks = request.POST.get('accessories_remarks', '')
            spec.startup_consumables_remarks = request.POST.get('startup_consumables_remarks', '')
            
            # IT Requirements Section - Check sub-toggles first
            spec.has_interface_system = 'has_interface_system' in request.POST
            spec.interface_system = request.POST.get('interface_system', '')
            spec.has_dicom = 'has_dicom' in request.POST
            spec.dicom = request.POST.get('dicom', '')
            spec.has_networking = 'has_networking' in request.POST
            spec.networking = request.POST.get('networking', '')
            spec.has_middleware = 'has_middleware' in request.POST
            spec.middleware = request.POST.get('middleware', '')
            spec.has_comm_protocol = 'has_comm_protocol' in request.POST
            spec.comm_protocol = request.POST.get('comm_protocol', '')
            spec.has_data_port = 'has_data_port' in request.POST
            spec.data_port = request.POST.get('data_port', '')
            spec.has_upgradeable = 'has_upgradeable' in request.POST
            spec.upgradeable = request.POST.get('upgradeable', '')
            spec.has_remote_support = 'has_remote_support' in request.POST
            spec.remote_support = request.POST.get('remote_support', '')

            # Cybersecurity Subsection
            spec.has_software_version = 'has_software_version' in request.POST
            spec.software_version = request.POST.get('software_version', '')
            spec.has_antivirus = 'has_antivirus' in request.POST
            spec.antivirus = request.POST.get('antivirus', '')
            spec.has_mds2 = 'has_mds2' in request.POST
            spec.mds2 = request.POST.get('mds2', '')
            spec.has_deactivation = 'has_deactivation' in request.POST
            spec.deactivation = request.POST.get('deactivation', '')
            spec.has_security_measures = 'has_security_measures' in request.POST
            spec.security_measures = request.POST.get('security_measures', '')

            # Auto-set has_cybersecurity if ANY cyber sub-field is enabled
            spec.has_cybersecurity = (
                'has_cybersecurity' in request.POST or
                spec.has_software_version or
                spec.has_antivirus or
                spec.has_mds2 or
                spec.has_deactivation or
                spec.has_security_measures
            )

            # Auto-set has_it_requirements if ANY IT sub-field is enabled
            spec.has_it_requirements = (
                'has_it_requirements' in request.POST or
                spec.has_interface_system or
                spec.has_dicom or
                spec.has_networking or
                spec.has_middleware or
                spec.has_comm_protocol or
                spec.has_data_port or
                spec.has_upgradeable or
                spec.has_remote_support or
                spec.has_cybersecurity
            )

            spec.it_requirements_remarks = request.POST.get('it_requirements_remarks', '')

            spec.has_ai_capability_field = 'has_ai_capability_field' in request.POST
            spec.ai_capability_field = request.POST.get('ai_capability_field', '')
            spec.has_ai_intended_use = 'has_ai_intended_use' in request.POST
            spec.ai_intended_use = request.POST.get('ai_intended_use', '')
            spec.has_ai_patient_impact = 'has_ai_patient_impact' in request.POST
            spec.ai_patient_impact = request.POST.get('ai_patient_impact', '')
            spec.has_ai_risk_classification = 'has_ai_risk_classification' in request.POST
            spec.ai_risk_classification = request.POST.get('ai_risk_classification', '')
            spec.has_ai_embedded = 'has_ai_embedded' in request.POST
            spec.ai_embedded = request.POST.get('ai_embedded', '')
            
            spec.has_ai_capabilities = (
                'has_ai_capabilities' in request.POST or
                spec.has_ai_capability_field or
                spec.has_ai_intended_use or
                spec.has_ai_patient_impact or
                spec.has_ai_risk_classification or
                spec.has_ai_embedded
            )
            
            spec.ai_capabilities_remarks = request.POST.get('ai_capabilities_remarks', '')

            # Medical Gases Outlet Section
            spec.has_medical_gases = (
                'has_medical_gases' in request.POST or
                len(medical_gases) > 0
            )
            spec.medical_gases_remarks = request.POST.get('medical_gases_remarks', '')

            # Medical Gases Outlet Section
            spec.has_medical_gases = (
                'has_medical_gases' in request.POST or
                len(medical_gases) > 0
            )
            spec.medical_gases_remarks = request.POST.get('medical_gases_remarks', '')

            # Room Requirements Section
            spec.has_shop_drawing = 'has_shop_drawing' in request.POST
            spec.shop_drawing = request.POST.get('shop_drawing', '')
            spec.has_pe_certification = 'has_pe_certification' in request.POST
            spec.pe_certification = request.POST.get('pe_certification', '')
            spec.has_unistruct = 'has_unistruct' in request.POST
            spec.unistruct = request.POST.get('unistruct', '')
            spec.has_builder_work_assessment = 'has_builder_work_assessment' in request.POST
            spec.builder_work_assessment = request.POST.get('builder_work_assessment', '')
            spec.has_ceiling_height = 'has_ceiling_height' in request.POST
            spec.ceiling_height = request.POST.get('ceiling_height', '')
            spec.has_warning_light = 'has_warning_light' in request.POST
            spec.warning_light = request.POST.get('warning_light', '')
            spec.has_warning_light_dimensions = 'has_warning_light_dimensions' in request.POST
            spec.warning_light_dimensions = request.POST.get('warning_light_dimensions', '')
            spec.has_lighting_level = 'has_lighting_level' in request.POST
            spec.lighting_level_white = request.POST.get('lighting_level_white', '')
            spec.lighting_level_red = request.POST.get('lighting_level_red', '')
            spec.has_light_installation = 'has_light_installation' in request.POST
            spec.light_installation_frames = request.POST.get('light_installation_frames', '')
            spec.light_installation_access = request.POST.get('light_installation_access', '')
            spec.has_av_system = 'has_av_system' in request.POST
            spec.av_system = request.POST.get('av_system', '')
            spec.room_temperature = request.POST.get('room_temperature', '')
            spec.room_humidity = request.POST.get('room_humidity', '')
            spec.room_other_requirements = request.POST.get('room_other_requirements', '')
            spec.room_requirements_remarks = request.POST.get('room_requirements_remarks', '')

            # Auto-set has_room_requirements if ANY room sub-field is enabled
            spec.has_room_requirements = (
                'has_room_requirements' in request.POST or
                spec.has_shop_drawing or
                spec.has_pe_certification or
                spec.has_unistruct or
                spec.has_builder_work_assessment or
                spec.has_ceiling_height or
                spec.has_warning_light or
                spec.has_av_system
            )

            # Medical Equipment Electrical Requirements Section
            spec.has_electrical_requirement = 'has_electrical_requirement' in request.POST 
            spec.electrical_requirement_type = request.POST.get('electrical_requirement_type', '230V')
            spec.electrical_requirement_amp = request.POST.get('electrical_requirement_amp', '')
            
            # Electrical Requirement Sub-components
            spec.has_power_plug = 'has_power_plug' in request.POST
            spec.power_plug = request.POST.get('power_plug', '')
            spec.has_power_cord = 'has_power_cord' in request.POST
            spec.power_cord = request.POST.get('power_cord', '')
            spec.power_consumption = request.POST.get('power_consumption', '')
            spec.has_fuse_holder = 'has_fuse_holder' in request.POST
            spec.fuse_holder = request.POST.get('fuse_holder', '')
            spec.has_transient_protection = 'has_transient_protection' in request.POST
            spec.transient_protection = request.POST.get('transient_protection', '')
            spec.has_circuit_breaker = 'has_circuit_breaker' in request.POST
            spec.circuit_breaker = request.POST.get('circuit_breaker', '')
            spec.has_distribution_box = 'has_distribution_box' in request.POST
            spec.distribution_box = request.POST.get('distribution_box', '')
            
            # Internal Battery
            spec.has_internal_battery = 'has_internal_battery' in request.POST
            spec.internal_battery = request.POST.get('internal_battery', '')
            spec.has_internal_battery_type = 'has_internal_battery_type' in request.POST
            spec.internal_battery_type = request.POST.get('internal_battery_type', '')
            spec.has_internal_battery_operating_time = 'has_internal_battery_operating_time' in request.POST
            spec.internal_battery_operating_time = request.POST.get('internal_battery_operating_time', '')
            spec.has_internal_battery_recharging_time = 'has_internal_battery_recharging_time' in request.POST
            spec.internal_battery_recharging_time = request.POST.get('internal_battery_recharging_time', '')
            spec.has_internal_battery_indicator = 'has_internal_battery_indicator' in request.POST
            spec.internal_battery_indicator = request.POST.get('internal_battery_indicator', '')
            
            # External Battery
            spec.has_external_battery = 'has_external_battery' in request.POST
            spec.external_battery = request.POST.get('external_battery', '')
            spec.has_external_battery_type = 'has_external_battery_type' in request.POST
            spec.external_battery_type = request.POST.get('external_battery_type', '')
            spec.has_external_battery_operating_time = 'has_external_battery_operating_time' in request.POST
            spec.external_battery_operating_time = request.POST.get('external_battery_operating_time', '')
            spec.has_external_battery_recharging_time = 'has_external_battery_recharging_time' in request.POST
            spec.external_battery_recharging_time = request.POST.get('external_battery_recharging_time', '')
            spec.has_external_battery_indicator = 'has_external_battery_indicator' in request.POST
            spec.external_battery_indicator = request.POST.get('external_battery_indicator', '')
            
            # UPS System
            spec.has_ups_system = 'has_ups_system' in request.POST
            spec.ups_system = request.POST.get('ups_system', '')
            spec.has_ups_coverage = 'has_ups_coverage' in request.POST
            spec.ups_coverage = request.POST.get('ups_coverage', '')
            spec.has_ups_power_rating = 'has_ups_power_rating' in request.POST
            spec.ups_power_rating = request.POST.get('ups_power_rating', '')
            spec.has_ups_iec_62040 = 'has_ups_iec_62040' in request.POST
            spec.ups_iec_62040 = request.POST.get('ups_iec_62040', '')
            
            # Compliance Certificates
            spec.has_iec_61010 = 'has_iec_61010' in request.POST
            spec.iec_61010 = request.POST.get('iec_61010', '')
            spec.has_iso_nsf = 'has_iso_nsf' in request.POST
            spec.iso_nsf = request.POST.get('iso_nsf', '')
            spec.has_iec_61326 = 'has_iec_61326' in request.POST
            spec.iec_61326 = request.POST.get('iec_61326', '')
            spec.has_iec_60601 = 'has_iec_60601' in request.POST
            spec.iec_60601 = request.POST.get('iec_60601', '')
            spec.has_iec_60529 = 'has_iec_60529' in request.POST
            spec.iec_60529 = request.POST.get('iec_60529', '')
            
            # Required Fields
            spec.energy_efficiency_cert = request.POST.get('energy_efficiency_cert', '')
            spec.safety_alerts = request.POST.get('safety_alerts', '')
            spec.electrical_requirements_remarks = request.POST.get('electrical_requirements_remarks', '')

            # Delivery, Installation & Acceptance Section
            # Optional Fields
            spec.has_installation_site_requirements = 'has_installation_site_requirements' in request.POST
            spec.installation_site_requirements = request.POST.get('installation_site_requirements', '')
            spec.has_site_readiness_inspection = 'has_site_readiness_inspection' in request.POST
            spec.site_readiness_inspection = request.POST.get('site_readiness_inspection', '')
            spec.has_pre_installation_commencement = 'has_pre_installation_commencement' in request.POST
            spec.pre_installation_commencement = request.POST.get('pre_installation_commencement', '')
            
            # Pre-Installation Sub-components
            spec.has_floor_trunking_cabling = 'has_floor_trunking_cabling' in request.POST
            spec.floor_trunking_cabling = request.POST.get('floor_trunking_cabling', '')
            spec.has_backfilling_screeding = 'has_backfilling_screeding' in request.POST
            spec.backfilling_screeding = request.POST.get('backfilling_screeding', '')
            
            spec.has_pre_installation_inspection = 'has_pre_installation_inspection' in request.POST
            spec.pre_installation_inspection = request.POST.get('pre_installation_inspection', '')
            
            # Required Fields (Delivery, Installation & Acceptance)
            spec.delivery_commencement_arrangement = request.POST.get('delivery_commencement_arrangement', '')
            spec.delivery_commencement_confirmation = request.POST.get('delivery_commencement_confirmation', '')
            spec.delivery_lead_time = request.POST.get('delivery_lead_time', '')
            spec.installation_costs_bidder_responsibility = request.POST.get('installation_costs_bidder_responsibility', '')
            spec.installation_costs_site_inspection = request.POST.get('installation_costs_site_inspection', '')
            spec.installation_costs_no_extra_claims = request.POST.get('installation_costs_no_extra_claims', '')
            spec.acceptance_testing_performance = request.POST.get('acceptance_testing_performance', '')
            spec.acceptance_testing_procedures = request.POST.get('acceptance_testing_procedures', '')
            spec.warranty_duration_coverage = request.POST.get('warranty_duration_coverage', '')
            spec.warranty_preventive_maintenance = request.POST.get('warranty_preventive_maintenance', '')
            spec.warranty_model_updates = request.POST.get('warranty_model_updates', '')
            spec.after_sales_support = request.POST.get('after_sales_support', '')
            spec.delivery_installation_remarks = request.POST.get('delivery_installation_remarks', '')
                
            # Update boolean fields
            spec.has_mda = request.POST.get('has_mda') == 'on'
            spec.has_fda = request.POST.get('has_fda') == 'on'
            spec.has_nea = request.POST.get('has_nea') == 'on'
            spec.has_moh = request.POST.get('has_moh') == 'on'
            spec.has_auth_letter = request.POST.get('has_auth_letter') == 'on'
            
            # Update license/clearance fields if provided
            if spec.has_mda:
                spec.mda_license = request.POST.get('mda_license', '')
            if spec.has_fda:
                spec.fda_clearance = request.POST.get('fda_clearance', '')
            if spec.has_nea:
                spec.nea_standards = request.POST.get('nea_standards', '')
            if spec.has_moh:
                spec.moh_guidelines = request.POST.get('moh_guidelines', '')
            if spec.has_auth_letter:
                spec.auth_letter = request.POST.get('auth_letter', '')
            
        else:
            # Create new spec
            umdns_number = safe_int(request.POST.get('umdns_number'))
            total_quantity = safe_int(request.POST.get('total_quantity'))

            # Check if UMDNS number already exists
            if umdns_number and Specification.objects.filter(umdns_number=umdns_number).exists():
                messages.error(request, f'UMDNS number {umdns_number} already exists. Please use a different number.')
                # Re-render form with submitted data preserved
                context = {
                    'spec': None,
                    'form_data': request.POST,  # Pass submitted data back to form
                }
                return render(request, 'spec_form_page1.html', context)
            
            # For drafts, allow empty required fields
            if not is_draft and (umdns_number is None or not request.POST.get('umdns_term')):
                messages.error(request, 'UMDNS Number and Term are required for final submission.')
                return redirect('spec_form_page1')
            
            # Check IT sub-toggles first (before creating spec)
            has_interface_system = 'has_interface_system' in request.POST
            has_dicom = 'has_dicom' in request.POST
            has_networking = 'has_networking' in request.POST
            has_middleware = 'has_middleware' in request.POST
            has_comm_protocol = 'has_comm_protocol' in request.POST
            has_data_port = 'has_data_port' in request.POST
            has_upgradeable = 'has_upgradeable' in request.POST
            has_remote_support = 'has_remote_support' in request.POST
            
            # Check cybersecurity sub-toggles
            has_software_version = 'has_software_version' in request.POST
            has_antivirus = 'has_antivirus' in request.POST
            has_mds2 = 'has_mds2' in request.POST
            has_deactivation = 'has_deactivation' in request.POST
            has_security_measures = 'has_security_measures' in request.POST
            
            # Auto-calculate has_cybersecurity
            has_cybersecurity = (
                'has_cybersecurity' in request.POST or
                has_software_version or
                has_antivirus or
                has_mds2 or
                has_deactivation or
                has_security_measures
            )
            
            # Auto-calculate has_it_requirements
            has_it_requirements = (
                'has_it_requirements' in request.POST or
                has_interface_system or
                has_dicom or
                has_networking or
                has_middleware or
                has_comm_protocol or
                has_data_port or
                has_upgradeable or
                has_remote_support or
                has_cybersecurity
            )

            # Check AI Capabilities sub-toggles
            has_ai_capability_field = 'has_ai_capability_field' in request.POST
            has_ai_intended_use = 'has_ai_intended_use' in request.POST
            has_ai_patient_impact = 'has_ai_patient_impact' in request.POST
            has_ai_risk_classification = 'has_ai_risk_classification' in request.POST
            has_ai_embedded = 'has_ai_embedded' in request.POST
            
            # Auto-calculate has_ai_capabilities
            has_ai_capabilities = (
                'has_ai_capabilities' in request.POST or
                has_ai_capability_field or
                has_ai_intended_use or
                has_ai_patient_impact or
                has_ai_risk_classification or
                has_ai_embedded
            )

            # Auto-calculate has_medical_gases
            has_medical_gases = (
                'has_medical_gases' in request.POST or
                len(medical_gases) > 0
            )

            # Room Requirements sub-toggles
            has_shop_drawing = 'has_shop_drawing' in request.POST
            has_pe_certification = 'has_pe_certification' in request.POST
            has_unistruct = 'has_unistruct' in request.POST
            has_builder_work_assessment = 'has_builder_work_assessment' in request.POST
            has_ceiling_height = 'has_ceiling_height' in request.POST
            has_warning_light = 'has_warning_light' in request.POST
            has_warning_light_dimensions = 'has_warning_light_dimensions' in request.POST
            has_lighting_level = 'has_lighting_level' in request.POST
            has_light_installation = 'has_light_installation' in request.POST
            has_av_system = 'has_av_system' in request.POST
            
            # Auto-calculate has_room_requirements
            has_room_requirements = (
                'has_room_requirements' in request.POST or
                has_shop_drawing or
                has_pe_certification or
                has_unistruct or
                has_builder_work_assessment or
                has_ceiling_height or
                has_warning_light or
                has_av_system
            )

            # Medical Equipment Electrical Requirements toggles
            has_electrical_requirement = 'has_electrical_requirement' in request.POST
            has_power_plug = 'has_power_plug' in request.POST
            has_power_cord = 'has_power_cord' in request.POST
            has_fuse_holder = 'has_fuse_holder' in request.POST
            has_transient_protection = 'has_transient_protection' in request.POST
            has_circuit_breaker = 'has_circuit_breaker' in request.POST
            has_distribution_box = 'has_distribution_box' in request.POST
            
            has_internal_battery = 'has_internal_battery' in request.POST
            has_internal_battery_type = 'has_internal_battery_type' in request.POST
            has_internal_battery_operating_time = 'has_internal_battery_operating_time' in request.POST
            has_internal_battery_recharging_time = 'has_internal_battery_recharging_time' in request.POST
            has_internal_battery_indicator = 'has_internal_battery_indicator' in request.POST
            
            has_external_battery = 'has_external_battery' in request.POST
            has_external_battery_type = 'has_external_battery_type' in request.POST
            has_external_battery_operating_time = 'has_external_battery_operating_time' in request.POST
            has_external_battery_recharging_time = 'has_external_battery_recharging_time' in request.POST
            has_external_battery_indicator = 'has_external_battery_indicator' in request.POST
            
            has_ups_system = 'has_ups_system' in request.POST
            has_ups_coverage = 'has_ups_coverage' in request.POST
            has_ups_power_rating = 'has_ups_power_rating' in request.POST
            has_ups_iec_62040 = 'has_ups_iec_62040' in request.POST
            
            has_iec_61010 = 'has_iec_61010' in request.POST
            has_iso_nsf = 'has_iso_nsf' in request.POST
            has_iec_61326 = 'has_iec_61326' in request.POST
            has_iec_60601 = 'has_iec_60601' in request.POST
            has_iec_60529 = 'has_iec_60529' in request.POST

             # Delivery, Installation & Acceptance toggles
            has_installation_site_requirements = 'has_installation_site_requirements' in request.POST
            has_site_readiness_inspection = 'has_site_readiness_inspection' in request.POST
            has_pre_installation_commencement = 'has_pre_installation_commencement' in request.POST
            has_floor_trunking_cabling = 'has_floor_trunking_cabling' in request.POST
            has_backfilling_screeding = 'has_backfilling_screeding' in request.POST
            has_pre_installation_inspection = 'has_pre_installation_inspection' in request.POST
            
            spec = Specification(
                umdns_number=umdns_number if umdns_number is not None else 0,
                umdns_term=request.POST.get('umdns_term', ''),
                total_quantity=total_quantity if total_quantity is not None else 0,
                location_quantity=request.POST.get('location_quantity', ''),
                description=request.POST.get('description', ''),
                general_remarks=request.POST.get('general_remarks', ''),
                manufacturer_name=request.POST.get('manufacturer_name', ''),
                brand=request.POST.get('brand', ''),
                model_name=request.POST.get('model_name', ''),
                year_first_production=request.POST.get('year_first_production', ''),
                expected_eol=request.POST.get('expected_eol', ''),
                brochure=request.POST.get('brochure', ''),
                instruction_for_use=request.POST.get('instruction_for_use', ''),
                model_picture=request.POST.get('model_picture', ''),
                country_of_manufacture=request.POST.get('country_of_manufacture', ''),
                device_remarks=request.POST.get('device_remarks', ''),
                has_mda=request.POST.get('has_mda') == 'on',
                has_fda=request.POST.get('has_fda') == 'on',
                has_nea=request.POST.get('has_nea') == 'on',
                has_moh=request.POST.get('has_moh') == 'on',
                has_auth_letter=request.POST.get('has_auth_letter') == 'on',
                mda_license=request.POST.get('mda_license', ''),
                fda_clearance=request.POST.get('fda_clearance', ''),
                nea_standards=request.POST.get('nea_standards', ''),
                moh_guidelines=request.POST.get('moh_guidelines', ''),
                auth_letter=request.POST.get('auth_letter', ''),
                cleaning_instruction=request.POST.get('cleaning_instruction', ''),
                product_demo_available=request.POST.get('product_demo_available', ''),
                device_dimension=request.POST.get('device_dimension', ''),
                device_weight=request.POST.get('device_weight', ''),
                clinical_remarks=request.POST.get('clinical_remarks', ''),
                accessories_remarks=request.POST.get('accessories_remarks', ''),
                startup_consumables_remarks=request.POST.get('startup_consumables_remarks', ''),
                # IT Requirements fields
                has_it_requirements=has_it_requirements,
                has_interface_system=has_interface_system,
                interface_system=request.POST.get('interface_system', ''),
                has_dicom=has_dicom,
                dicom=request.POST.get('dicom', ''),
                has_networking=has_networking,
                networking=request.POST.get('networking', ''),
                has_middleware=has_middleware,
                middleware=request.POST.get('middleware', ''),
                has_comm_protocol=has_comm_protocol,
                comm_protocol=request.POST.get('comm_protocol', ''),
                has_data_port=has_data_port,
                data_port=request.POST.get('data_port', ''),
                has_upgradeable=has_upgradeable,
                upgradeable=request.POST.get('upgradeable', ''),
                has_remote_support=has_remote_support,
                remote_support=request.POST.get('remote_support', ''),
                # Cybersecurity fields
                has_cybersecurity=has_cybersecurity,
                has_software_version=has_software_version,
                software_version=request.POST.get('software_version', ''),
                has_antivirus=has_antivirus,
                antivirus=request.POST.get('antivirus', ''),
                has_mds2=has_mds2,
                mds2=request.POST.get('mds2', ''),
                has_deactivation=has_deactivation,
                deactivation=request.POST.get('deactivation', ''),
                has_security_measures=has_security_measures,
                security_measures=request.POST.get('security_measures', ''),
                it_requirements_remarks=request.POST.get('it_requirements_remarks', ''),
                # AI Capabilities fields
                has_ai_capabilities=has_ai_capabilities,
                has_ai_capability_field=has_ai_capability_field,
                ai_capability_field=request.POST.get('ai_capability_field', ''),
                has_ai_intended_use=has_ai_intended_use,
                ai_intended_use=request.POST.get('ai_intended_use', ''),
                has_ai_patient_impact=has_ai_patient_impact,
                ai_patient_impact=request.POST.get('ai_patient_impact', ''),
                has_ai_risk_classification=has_ai_risk_classification,
                ai_risk_classification=request.POST.get('ai_risk_classification', ''),
                has_ai_embedded=has_ai_embedded,
                ai_embedded=request.POST.get('ai_embedded', ''),
                ai_capabilities_remarks=request.POST.get('ai_capabilities_remarks', ''),
                # Medical Gases fields
                has_medical_gases=has_medical_gases,
                medical_gases_remarks=request.POST.get('medical_gases_remarks', ''),
                # Room Requirements fields
                has_room_requirements=has_room_requirements,
                has_shop_drawing=has_shop_drawing,
                shop_drawing=request.POST.get('shop_drawing', ''),
                has_pe_certification=has_pe_certification,
                pe_certification=request.POST.get('pe_certification', ''),
                has_unistruct=has_unistruct,
                unistruct=request.POST.get('unistruct', ''),
                has_builder_work_assessment=has_builder_work_assessment,
                builder_work_assessment=request.POST.get('builder_work_assessment', ''),
                has_ceiling_height=has_ceiling_height,
                ceiling_height=request.POST.get('ceiling_height', ''),
                has_warning_light=has_warning_light,
                warning_light=request.POST.get('warning_light', ''),
                has_warning_light_dimensions=has_warning_light_dimensions,
                warning_light_dimensions=request.POST.get('warning_light_dimensions', ''),
                has_lighting_level=has_lighting_level,
                lighting_level_white=request.POST.get('lighting_level_white', ''),
                lighting_level_red=request.POST.get('lighting_level_red', ''),
                has_light_installation=has_light_installation,
                light_installation_frames=request.POST.get('light_installation_frames', ''),
                light_installation_access=request.POST.get('light_installation_access', ''),
                has_av_system=has_av_system,
                av_system=request.POST.get('av_system', ''),
                room_temperature=request.POST.get('room_temperature', ''),
                room_humidity=request.POST.get('room_humidity', ''),
                room_other_requirements=request.POST.get('room_other_requirements', ''),
                room_requirements_remarks=request.POST.get('room_requirements_remarks', ''),
                # Medical Equipment Electrical Requirements fields
                has_electrical_requirement=has_electrical_requirement,
                electrical_requirement_type=request.POST.get('electrical_requirement_type', '230V'),
                electrical_requirement_amp=request.POST.get('electrical_requirement_amp', ''),
                has_power_plug=has_power_plug,
                power_plug=request.POST.get('power_plug', ''),
                has_power_cord=has_power_cord,
                power_cord=request.POST.get('power_cord', ''),
                power_consumption=request.POST.get('power_consumption', ''),
                has_fuse_holder=has_fuse_holder,
                fuse_holder=request.POST.get('fuse_holder', ''),
                has_transient_protection=has_transient_protection,
                transient_protection=request.POST.get('transient_protection', ''),
                has_circuit_breaker=has_circuit_breaker,
                circuit_breaker=request.POST.get('circuit_breaker', ''),
                has_distribution_box=has_distribution_box,
                distribution_box=request.POST.get('distribution_box', ''),
                has_internal_battery=has_internal_battery,
                internal_battery=request.POST.get('internal_battery', ''),
                has_internal_battery_type=has_internal_battery_type,
                internal_battery_type=request.POST.get('internal_battery_type', ''),
                has_internal_battery_operating_time=has_internal_battery_operating_time,
                internal_battery_operating_time=request.POST.get('internal_battery_operating_time', ''),
                has_internal_battery_recharging_time=has_internal_battery_recharging_time,
                internal_battery_recharging_time=request.POST.get('internal_battery_recharging_time', ''),
                has_internal_battery_indicator=has_internal_battery_indicator,
                internal_battery_indicator=request.POST.get('internal_battery_indicator', ''),
                has_external_battery=has_external_battery,
                external_battery=request.POST.get('external_battery', ''),
                has_external_battery_type=has_external_battery_type,
                external_battery_type=request.POST.get('external_battery_type', ''),
                has_external_battery_operating_time=has_external_battery_operating_time,
                external_battery_operating_time=request.POST.get('external_battery_operating_time', ''),
                has_external_battery_recharging_time=has_external_battery_recharging_time,
                external_battery_recharging_time=request.POST.get('external_battery_recharging_time', ''),
                has_external_battery_indicator=has_external_battery_indicator,
                external_battery_indicator=request.POST.get('external_battery_indicator', ''),
                has_ups_system=has_ups_system,
                ups_system=request.POST.get('ups_system', ''),
                has_ups_coverage=has_ups_coverage,
                ups_coverage=request.POST.get('ups_coverage', ''),
                has_ups_power_rating=has_ups_power_rating,
                ups_power_rating=request.POST.get('ups_power_rating', ''),
                has_ups_iec_62040=has_ups_iec_62040,
                ups_iec_62040=request.POST.get('ups_iec_62040', ''),
                has_iec_61010=has_iec_61010,
                iec_61010=request.POST.get('iec_61010', ''),
                has_iso_nsf=has_iso_nsf,
                iso_nsf=request.POST.get('iso_nsf', ''),
                has_iec_61326=has_iec_61326,
                iec_61326=request.POST.get('iec_61326', ''),
                has_iec_60601=has_iec_60601,
                iec_60601=request.POST.get('iec_60601', ''),
                has_iec_60529=has_iec_60529,
                iec_60529=request.POST.get('iec_60529', ''),
                energy_efficiency_cert=request.POST.get('energy_efficiency_cert', ''),
                safety_alerts=request.POST.get('safety_alerts', ''),
                electrical_requirements_remarks=request.POST.get('electrical_requirements_remarks', ''),
                # Delivery, Installation & Acceptance fields
                has_installation_site_requirements=has_installation_site_requirements,
                installation_site_requirements=request.POST.get('installation_site_requirements', ''),
                has_site_readiness_inspection=has_site_readiness_inspection,
                site_readiness_inspection=request.POST.get('site_readiness_inspection', ''),
                has_pre_installation_commencement=has_pre_installation_commencement,
                pre_installation_commencement=request.POST.get('pre_installation_commencement', ''),
                has_floor_trunking_cabling=has_floor_trunking_cabling,
                floor_trunking_cabling=request.POST.get('floor_trunking_cabling', ''),
                has_backfilling_screeding=has_backfilling_screeding,
                backfilling_screeding=request.POST.get('backfilling_screeding', ''),
                has_pre_installation_inspection=has_pre_installation_inspection,
                pre_installation_inspection=request.POST.get('pre_installation_inspection', ''),
                delivery_commencement_arrangement=request.POST.get('delivery_commencement_arrangement', ''),
                delivery_commencement_confirmation=request.POST.get('delivery_commencement_confirmation', ''),
                delivery_lead_time=request.POST.get('delivery_lead_time', ''),
                installation_costs_bidder_responsibility=request.POST.get('installation_costs_bidder_responsibility', ''),
                installation_costs_site_inspection=request.POST.get('installation_costs_site_inspection', ''),
                installation_costs_no_extra_claims=request.POST.get('installation_costs_no_extra_claims', ''),
                acceptance_testing_performance=request.POST.get('acceptance_testing_performance', ''),
                acceptance_testing_procedures=request.POST.get('acceptance_testing_procedures', ''),
                warranty_duration_coverage=request.POST.get('warranty_duration_coverage', ''),
                warranty_preventive_maintenance=request.POST.get('warranty_preventive_maintenance', ''),
                warranty_model_updates=request.POST.get('warranty_model_updates', ''),
                after_sales_support=request.POST.get('after_sales_support', ''),
                delivery_installation_remarks=request.POST.get('delivery_installation_remarks', ''),
                # Draft
                is_draft=is_draft
            )

        # Extract priority data for ALL fields (including default values)
        field_priorities = {}
        
        # Get existing priorities if updating
        if spec and spec.field_priorities:
            field_priorities = spec.field_priorities.copy()
        
        # Update with submitted priorities (will override defaults if changed)
        for key in request.POST:
            if key.startswith('priority_'):
                field_name = key.replace('priority_', '')
                field_priorities[field_name] = request.POST[key]
        
        # Also capture priorities from hidden fields in the form
        # This ensures default "not_specified" values are saved even if not changed
        priority_fields = [
            # General Info
            'umdns_number', 'umdns_term', 'total_quantity', 'location_quantity', 'description', 'general_remarks',
            # Device Info
            'manufacturer_name', 'brand', 'model_name', 'year_first_production', 'expected_eol',
            'brochure', 'instruction_for_use', 'model_picture', 'country_of_manufacture', 'device_remarks',
            'mda_license', 'fda_clearance', 'nea_standards', 'moh_guidelines', 'auth_letter',
            'cleaning_instruction', 'product_demo_available', 'device_dimension', 'device_weight',
            # IT Requirements
            'interface_system', 'dicom', 'networking', 'middleware', 'comm_protocol', 'data_port',
            'upgradeable', 'remote_support', 'software_version', 'antivirus', 'mds2', 'deactivation',
            'security_measures', 'it_requirements_remarks',
            # AI Capabilities
            'ai_capability_field', 'ai_intended_use', 'ai_patient_impact', 'ai_risk_classification',
            'ai_embedded', 'ai_capabilities_remarks',
            # Room Requirements
            'shop_drawing', 'pe_certification', 'unistruct', 'builder_work_assessment', 'ceiling_height',
            'warning_light', 'warning_light_dimensions', 'lighting_level_white', 'lighting_level_red',
            'light_installation_frames', 'light_installation_access', 'av_system', 'room_temperature',
            'room_humidity', 'room_other_requirements', 'room_requirements_remarks',
            # Medical Equipment Electrical Requirements
            'electrical_requirement_amp', 'power_plug', 'power_cord', 'power_consumption', 'fuse_holder',
            'transient_protection', 'circuit_breaker', 'distribution_box', 'internal_battery',
            'internal_battery_type', 'internal_battery_operating_time', 'internal_battery_recharging_time',
            'internal_battery_indicator', 'external_battery', 'external_battery_type',
            'external_battery_operating_time', 'external_battery_recharging_time', 'external_battery_indicator',
            'ups_system', 'ups_coverage', 'ups_power_rating', 'ups_iec_62040', 'iec_61010', 'iso_nsf',
            'iec_61326', 'iec_60601', 'iec_60529', 'energy_efficiency_cert', 'safety_alerts',
            'electrical_requirements_remarks'
            # Delivery, Installation & Acceptance
            'installation_site_requirements', 'site_readiness_inspection', 'pre_installation_commencement',
            'floor_trunking_cabling', 'backfilling_screeding', 'pre_installation_inspection',
            'delivery_commencement_arrangement', 'delivery_commencement_confirmation', 'delivery_lead_time',
            'installation_costs_bidder_responsibility', 'installation_costs_site_inspection', 
            'installation_costs_no_extra_claims', 'acceptance_testing_performance', 
            'acceptance_testing_procedures', 'warranty_duration_coverage', 'warranty_preventive_maintenance',
            'warranty_model_updates', 'after_sales_support'
        ]
        
        # Set default priority for any field that doesn't have one yet
        for field in priority_fields:
            if field not in field_priorities:
                field_priorities[field] = 'not_specified'

        spec.field_priorities = field_priorities
        
        # Set JSON fields (parsed earlier) - THIS IS THE KEY FIX!
        spec.custom_fields = custom_fields
        spec.clinical_applications = clinical_applications
        spec.accessories_required = accessories_required
        spec.startup_consumables = startup_consumables
        spec.components = components
        spec.comparison_table_data = comparison_table_data
        spec.medical_gases = medical_gases 
        
        # Update draft timestamp if saving as draft
        if is_draft:
            spec.draft_saved_at = timezone.now()
        
        spec.save()
        
        # Success message and redirect
        if is_draft:
            messages.success(request, 'Draft saved successfully!')
            return redirect('view_spec', pk=spec.pk)
        else:
            messages.success(request, 'Specification completed successfully!')
            return redirect('view_spec', pk=spec.pk)
    
    # GET request - show form
    context = {'spec': spec}
    return render(request, 'spec_form_page1.html', context)



def spec_form_page1_edit(request, spec_id):
    """
    Edit an existing specification.
    
    Same behavior as spec_form_page1 but updates existing record.
    Draft saves update draft_saved_at, final submissions clear is_draft flag.
    """
    spec = get_object_or_404(Specification, pk=spec_id)
    
    if request.method == "POST":
        is_draft = request.POST.get('is_draft') == 'true'
        
        # Helper function to safely convert to int
        def safe_int(value, default=None):
            if value == '' or value is None:
                return default
            try:
                return int(value)
            except (ValueError, TypeError):
                return default
        
        # Parse JSON fields (sent by JavaScript)
        try:
            custom_fields = json.loads(request.POST.get('custom_fields', '[]'))
            clinical_applications = json.loads(request.POST.get('clinical_applications', '[]'))
            accessories_required = json.loads(request.POST.get('accessories_required', '[]'))
            startup_consumables = json.loads(request.POST.get('startup_consumables', '[]'))
            components = json.loads(request.POST.get('components_data', '[]'))
            medical_gases = json.loads(request.POST.get('medical_gases', '[]')) 
            
            # Parse comparison table data
            comparison_data_raw = request.POST.get('comparison_table_data', '{}')
            comparison_data = json.loads(comparison_data_raw) if comparison_data_raw else {}
            
        except json.JSONDecodeError as e:
            messages.error(request, f'Error parsing field data: {str(e)}')
            logger.warning('Could not parse posted field data: %s', e)
            return redirect('spec_form_page1_edit', spec_id=spec.pk)
        
        new_umdns = safe_int(request.POST.get("umdns_number"))
        old_umdns = spec.umdns_number  # Store original UMDNS
        
        if new_umdns and new_umdns != old_umdns:
            if Specification.objects.filter(umdns_number=new_umdns).exclude(id=spec.id).exists():
                messages.error(request, f'UMDNS number {new_umdns} already exists. Please use a different number.')
                # Re-render form with current spec data (don't save the duplicate)
                context = {
                    'spec': spec,
                    'form_data': request.POST,
                }
                return render(request, 'spec_form_page1.html', context)
        
        # Update all fields (only after validation passes)
        spec.umdns_number = safe_int(request.POST.get("umdns_number"), spec.umdns_number)
            
        spec.umdns_term = request.POST.get("umdns_term") or spec.umdns_term
        spec.total_quantity = safe_int(request.POST.get("total_quantity"), spec.total_quantity)
        spec.location_quantity = request.POST.get("location_quantity", spec.location_quantity)
        spec.description = request.POST.get("description", spec.description)
        spec.general_remarks = request.POST.get("general_remarks", "")
        spec.manufacturer_name = request.POST.get("manufacturer_name", spec.manufacturer_name)
        spec.brand = request.POST.get("brand", spec.brand)
        spec.model_name = request.POST.get("model_name", spec.model_name)
        spec.year_first_production = request.POST.get("year_first_production", spec.year_first_production)
        spec.expected_eol = request.POST.get("expected_eol", spec.expected_eol)
        spec.brochure = request.POST.get("brochure", spec.brochure)
        spec.instruction_for_use = request.POST.get("instruction_for_use", spec.instruction_for_use)
        spec.device_remarks = request.POST.get("device_remarks", "")
        spec.model_picture = request.POST.get("model_picture", "")
        spec.country_of_manufacture = request.POST.get('country_of_manufacture', '')
        spec.cleaning_instruction = request.POST.get("cleaning_instruction", "")
        spec.product_demo_available = request.POST.get("product_demo_available", "")
        spec.device_dimension = request.POST.get("device_dimension", "")
        spec.device_weight = request.POST.get("device_weight", "")
        spec.clinical_remarks = request.POST.get("clinical_remarks", "")
        spec.accessories_remarks = request.POST.get("accessories_remarks", "")
        spec.startup_consumables_remarks = request.POST.get("startup_consumables_remarks", "")

        # IT Requirements Section - Check sub-toggles first
        spec.has_interface_system = 'has_interface_system' in request.POST
        spec.interface_system = request.POST.get('interface_system', '')
        spec.has_dicom = 'has_dicom' in request.POST
        spec.dicom = request.POST.get('dicom', '')
        spec.has_networking = 'has_networking' in request.POST
        spec.networking = request.POST.get('networking', '')
        spec.has_middleware = 'has_middleware' in request.POST
        spec.middleware = request.POST.get('middleware', '')
        spec.has_comm_protocol = 'has_comm_protocol' in request.POST
        spec.comm_protocol = request.POST.get('comm_protocol', '')
        spec.has_data_port = 'has_data_port' in request.POST
        spec.data_port = request.POST.get('data_port', '')
        spec.has_upgradeable = 'has_upgradeable' in request.POST
        spec.upgradeable = request.POST.get('upgradeable', '')
        spec.has_remote_support = 'has_remote_support' in request.POST
        spec.remote_support = request.POST.get('remote_support', '')

        # Cybersecurity Subsection
        spec.has_software_version = 'has_software_version' in request.POST
        spec.software_version = request.POST.get('software_version', '')
        spec.has_antivirus = 'has_antivirus' in request.POST
        spec.antivirus = request.POST.get('antivirus', '')
        spec.has_mds2 = 'has_mds2' in request.POST
        spec.mds2 = request.POST.get('mds2', '')
        spec.has_deactivation = 'has_deactivation' in request.POST
        spec.deactivation = request.POST.get('deactivation', '')
        spec.has_security_measures = 'has_security_measures' in request.POST
        spec.security_measures = request.POST.get('security_measures', '')

        # Auto-set has_cybersecurity if ANY cyber sub-field is enabled
        spec.has_cybersecurity = (
            'has_cybersecurity' in request.POST or
            spec.has_software_version or
            spec.has_antivirus or
            spec.has_mds2 or
            spec.has_deactivation or
            spec.has_security_measures
        )

        # Auto-set has_it_requirements if ANY IT sub-field is enabled
        spec.has_it_requirements = (
            'has_it_requirements' in request.POST or
            spec.has_interface_system or
            spec.has_dicom or
            spec.has_networking or
            spec.has_middleware or
            spec.has_comm_protocol or
            spec.has_data_port or
            spec.has_upgradeable or
            spec.has_remote_support or
            spec.has_cybersecurity
        )

        spec.it_requirements_remarks = request.POST.get('it_requirements_remarks', '')

        # AI Capabilities Section
        spec.has_ai_capability_field = 'has_ai_capability_field' in request.POST
        spec.ai_capability_field = request.POST.get('ai_capability_field', '')
        spec.has_ai_intended_use = 'has_ai_intended_use' in request.POST
        spec.ai_intended_use = request.POST.get('ai_intended_use', '')
        spec.has_ai_patient_impact = 'has_ai_patient_impact' in request.POST
        spec.ai_patient_impact = request.POST.get('ai_patient_impact', '')
        spec.has_ai_risk_classification = 'has_ai_risk_classification' in request.POST
        spec.ai_risk_classification = request.POST.get('ai_risk_classification', '')
        spec.has_ai_embedded = 'has_ai_embedded' in request.POST
        spec.ai_embedded = request.POST.get('ai_embedded', '')
        
        # Auto-set has_ai_capabilities if ANY AI sub-field is enabled
        spec.has_ai_capabilities = (
            'has_ai_capabilities' in request.POST or
            spec.has_ai_capability_field or
            spec.has_ai_intended_use or
            spec.has_ai_patient_impact or
            spec.has_ai_risk_classification or
            spec.has_ai_embedded
        )
        
        spec.ai_capabilities_remarks = request.POST.get('ai_capabilities_remarks', '')

        # Medical Gases Outlet Section
        spec.has_medical_gases = (
            'has_medical_gases' in request.POST or
            len(medical_gases) > 0
        )
        spec.medical_gases_remarks = request.POST.get('medical_gases_remarks', '')

        # Room Requirements Section
        spec.has_shop_drawing = 'has_shop_drawing' in request.POST
        spec.shop_drawing = request.POST.get('shop_drawing', '')
        spec.has_pe_certification = 'has_pe_certification' in request.POST
        spec.pe_certification = request.POST.get('pe_certification', '')
        spec.has_unistruct = 'has_unistruct' in request.POST
        spec.unistruct = request.POST.get('unistruct', '')
        spec.has_builder_work_assessment = 'has_builder_work_assessment' in request.POST
        spec.builder_work_assessment = request.POST.get('builder_work_assessment', '')
        spec.has_ceiling_height = 'has_ceiling_height' in request.POST
        spec.ceiling_height = request.POST.get('ceiling_height', '')
        spec.has_warning_light = 'has_warning_light' in request.POST
        spec.warning_light = request.POST.get('warning_light', '')
        spec.has_warning_light_dimensions = 'has_warning_light_dimensions' in request.POST
        spec.warning_light_dimensions = request.POST.get('warning_light_dimensions', '')
        spec.has_lighting_level = 'has_lighting_level' in request.POST
        spec.lighting_level_white = request.POST.get('lighting_level_white', '')
        spec.lighting_level_red = request.POST.get('lighting_level_red', '')
        spec.has_light_installation = 'has_light_installation' in request.POST
        spec.light_installation_frames = request.POST.get('light_installation_frames', '')
        spec.light_installation_access = request.POST.get('light_installation_access', '')
        spec.has_av_system = 'has_av_system' in request.POST
        spec.av_system = request.POST.get('av_system', '')
        spec.room_temperature = request.POST.get('room_temperature', '')
        spec.room_humidity = request.POST.get('room_humidity', '')
        spec.room_other_requirements = request.POST.get('room_other_requirements', '')
        spec.room_requirements_remarks = request.POST.get('room_requirements_remarks', '')

        # Auto-set has_room_requirements if ANY room sub-field is enabled
        spec.has_room_requirements = (
            'has_room_requirements' in request.POST or
            spec.has_shop_drawing or
            spec.has_pe_certification or
            spec.has_unistruct or
            spec.has_builder_work_assessment or
            spec.has_ceiling_height or
            spec.has_warning_light or
            spec.has_av_system
        )

        # Medical Equipment Electrical Requirements Section
        spec.has_electrical_requirement = 'has_electrical_requirement' in request.POST
        spec.electrical_requirement_type = request.POST.get('electrical_requirement_type', '230V')
        spec.electrical_requirement_amp = request.POST.get('electrical_requirement_amp', '')
        
        # Electrical Requirement Sub-components
        spec.has_power_plug = 'has_power_plug' in request.POST
        spec.power_plug = request.POST.get('power_plug', '')
        spec.has_power_cord = 'has_power_cord' in request.POST
        spec.power_cord = request.POST.get('power_cord', '')
        spec.power_consumption = request.POST.get('power_consumption', '')
        spec.has_fuse_holder = 'has_fuse_holder' in request.POST
        spec.fuse_holder = request.POST.get('fuse_holder', '')
        spec.has_transient_protection = 'has_transient_protection' in request.POST
        spec.transient_protection = request.POST.get('transient_protection', '')
        spec.has_circuit_breaker = 'has_circuit_breaker' in request.POST
        spec.circuit_breaker = request.POST.get('circuit_breaker', '')
        spec.has_distribution_box = 'has_distribution_box' in request.POST
        spec.distribution_box = request.POST.get('distribution_box', '')
        
        # Internal Battery
        spec.has_internal_battery = 'has_internal_battery' in request.POST
        spec.internal_battery = request.POST.get('internal_battery', '')
        spec.has_internal_battery_type = 'has_internal_battery_type' in request.POST
        spec.internal_battery_type = request.POST.get('internal_battery_type', '')
        spec.has_internal_battery_operating_time = 'has_internal_battery_operating_time' in request.POST
        spec.internal_battery_operating_time = request.POST.get('internal_battery_operating_time', '')
        spec.has_internal_battery_recharging_time = 'has_internal_battery_recharging_time' in request.POST
        spec.internal_battery_recharging_time = request.POST.get('internal_battery_recharging_time', '')
        spec.has_internal_battery_indicator = 'has_internal_battery_indicator' in request.POST
        spec.internal_battery_indicator = request.POST.get('internal_battery_indicator', '')
        
        # External Battery
        spec.has_external_battery = 'has_external_battery' in request.POST
        spec.external_battery = request.POST.get('external_battery', '')
        spec.has_external_battery_type = 'has_external_battery_type' in request.POST
        spec.external_battery_type = request.POST.get('external_battery_type', '')
        spec.has_external_battery_operating_time = 'has_external_battery_operating_time' in request.POST
        spec.external_battery_operating_time = request.POST.get('external_battery_operating_time', '')
        spec.has_external_battery_recharging_time = 'has_external_battery_recharging_time' in request.POST
        spec.external_battery_recharging_time = request.POST.get('external_battery_recharging_time', '')
        spec.has_external_battery_indicator = 'has_external_battery_indicator' in request.POST
        spec.external_battery_indicator = request.POST.get('external_battery_indicator', '')
        
        # UPS System
        spec.has_ups_system = 'has_ups_system' in request.POST
        spec.ups_system = request.POST.get('ups_system', '')
        spec.has_ups_coverage = 'has_ups_coverage' in request.POST
        spec.ups_coverage = request.POST.get('ups_coverage', '')
        spec.has_ups_power_rating = 'has_ups_power_rating' in request.POST
        spec.ups_power_rating = request.POST.get('ups_power_rating', '')
        spec.has_ups_iec_62040 = 'has_ups_iec_62040' in request.POST
        spec.ups_iec_62040 = request.POST.get('ups_iec_62040', '')
        
        # Compliance Certificates
        spec.has_iec_61010 = 'has_iec_61010' in request.POST
        spec.iec_61010 = request.POST.get('iec_61010', '')
        spec.has_iso_nsf = 'has_iso_nsf' in request.POST
        spec.iso_nsf = request.POST.get('iso_nsf', '')
        spec.has_iec_61326 = 'has_iec_61326' in request.POST
        spec.iec_61326 = request.POST.get('iec_61326', '')
        spec.has_iec_60601 = 'has_iec_60601' in request.POST
        spec.iec_60601 = request.POST.get('iec_60601', '')
        spec.has_iec_60529 = 'has_iec_60529' in request.POST
        spec.iec_60529 = request.POST.get('iec_60529', '')
        
        # Required Fields
        spec.energy_efficiency_cert = request.POST.get('energy_efficiency_cert', '')
        spec.safety_alerts = request.POST.get('safety_alerts', '')
        spec.electrical_requirements_remarks = request.POST.get('electrical_requirements_remarks', '')

        # Delivery, Installation & Acceptance Section
        # Optional Fields
        spec.has_installation_site_requirements = 'has_installation_site_requirements' in request.POST
        spec.installation_site_requirements = request.POST.get('installation_site_requirements', '')
        spec.has_site_readiness_inspection = 'has_site_readiness_inspection' in request.POST
        spec.site_readiness_inspection = request.POST.get('site_readiness_inspection', '')
        spec.has_pre_installation_commencement = 'has_pre_installation_commencement' in request.POST
        spec.pre_installation_commencement = request.POST.get('pre_installation_commencement', '')
        
        # Pre-Installation Sub-components
        spec.has_floor_trunking_cabling = 'has_floor_trunking_cabling' in request.POST
        spec.floor_trunking_cabling = request.POST.get('floor_trunking_cabling', '')
        spec.has_backfilling_screeding = 'has_backfilling_screeding' in request.POST
        spec.backfilling_screeding = request.POST.get('backfilling_screeding', '')
        
        spec.has_pre_installation_inspection = 'has_pre_installation_inspection' in request.POST
        spec.pre_installation_inspection = request.POST.get('pre_installation_inspection', '')
        
        # Required Fields (Delivery, Installation & Acceptance)
        spec.delivery_commencement_arrangement = request.POST.get('delivery_commencement_arrangement', '')
        spec.delivery_commencement_confirmation = request.POST.get('delivery_commencement_confirmation', '')
        spec.delivery_lead_time = request.POST.get('delivery_lead_time', '')
        spec.installation_costs_bidder_responsibility = request.POST.get('installation_costs_bidder_responsibility', '')
        spec.installation_costs_site_inspection = request.POST.get('installation_costs_site_inspection', '')
        spec.installation_costs_no_extra_claims = request.POST.get('installation_costs_no_extra_claims', '')
        spec.acceptance_testing_performance = request.POST.get('acceptance_testing_performance', '')
        spec.acceptance_testing_procedures = request.POST.get('acceptance_testing_procedures', '')
        spec.warranty_duration_coverage = request.POST.get('warranty_duration_coverage', '')
        spec.warranty_preventive_maintenance = request.POST.get('warranty_preventive_maintenance', '')
        spec.warranty_model_updates = request.POST.get('warranty_model_updates', '')
        spec.after_sales_support = request.POST.get('after_sales_support', '')
        spec.delivery_installation_remarks = request.POST.get('delivery_installation_remarks', '')
        
        # Update boolean fields
        spec.has_mda = "has_mda" in request.POST
        spec.has_fda = "has_fda" in request.POST
        spec.has_nea = "has_nea" in request.POST
        spec.has_moh = "has_moh" in request.POST
        spec.has_auth_letter = "has_auth_letter" in request.POST
        
        # Update license/clearance fields
        spec.mda_license = request.POST.get("mda_license", "")
        spec.fda_clearance = request.POST.get("fda_clearance", "")
        spec.nea_standards = request.POST.get("nea_standards", "")
        spec.moh_guidelines = request.POST.get("moh_guidelines", "")
        spec.auth_letter = request.POST.get("auth_letter", "")
        
        # Set JSON fields (parsed earlier)
        spec.custom_fields = custom_fields
        spec.clinical_applications = clinical_applications
        spec.accessories_required = accessories_required
        spec.startup_consumables = startup_consumables
        spec.components = components
        spec.comparison_table_data = comparison_data
        spec.medical_gases = medical_gases
        
        spec.is_draft = is_draft
        
        if is_draft:
            spec.draft_saved_at = timezone.now()

        
        # Extract priority data for ALL fields (including default values)
        field_priorities = {}
        
        # Get existing priorities if updating
        if spec and spec.field_priorities:
            field_priorities = spec.field_priorities.copy()
        
        # Update with submitted priorities (will override defaults if changed)
        for key in request.POST:
            if key.startswith('priority_'):
                field_name = key.replace('priority_', '')
                field_priorities[field_name] = request.POST[key]
        
        # Also capture priorities from hidden fields in the form
        # This ensures default "not_specified" values are saved even if not changed
        priority_fields = [
            # General Info
            'umdns_number', 'umdns_term', 'total_quantity', 'location_quantity', 'description', 'general_remarks',
            # Device Info
            'manufacturer_name', 'brand', 'model_name', 'year_first_production', 'expected_eol',
            'brochure', 'instruction_for_use', 'model_picture', 'country_of_manufacture', 'device_remarks',
            'mda_license', 'fda_clearance', 'nea_standards', 'moh_guidelines', 'auth_letter',
            'cleaning_instruction', 'product_demo_available', 'device_dimension', 'device_weight',
            # IT Requirements
            'interface_system', 'dicom', 'networking', 'middleware', 'comm_protocol', 'data_port',
            'upgradeable', 'remote_support', 'software_version', 'antivirus', 'mds2', 'deactivation',
            'security_measures', 'it_requirements_remarks',
            # AI Capabilities
            'ai_capability_field', 'ai_intended_use', 'ai_patient_impact', 'ai_risk_classification',
            'ai_embedded', 'ai_capabilities_remarks',
            # Room Requirements
            'shop_drawing', 'pe_certification', 'unistruct', 'builder_work_assessment', 'ceiling_height',
            'warning_light', 'warning_light_dimensions', 'lighting_level_white', 'lighting_level_red',
            'light_installation_frames', 'light_installation_access', 'av_system', 'room_temperature',
            'room_humidity', 'room_other_requirements', 'room_requirements_remarks',
            # Medical Equipment Electrical Requirements
            'electrical_requirement_amp', 'power_plug', 'power_cord', 'power_consumption', 'fuse_holder',
            'transient_protection', 'circuit_breaker', 'distribution_box', 'internal_battery',
            'internal_battery_type', 'internal_battery_operating_time', 'internal_battery_recharging_time',
            'internal_battery_indicator', 'external_battery', 'external_battery_type',
            'external_battery_operating_time', 'external_battery_recharging_time', 'external_battery_indicator',
            'ups_system', 'ups_coverage', 'ups_power_rating', 'ups_iec_62040', 'iec_61010', 'iso_nsf',
            'iec_61326', 'iec_60601', 'iec_60529', 'energy_efficiency_cert', 'safety_alerts',
            'electrical_requirements_remarks'
        ]
        
        # Set default priority for any field that doesn't have one yet
        for field in priority_fields:
            if field not in field_priorities:
                field_priorities[field] = 'not_specified'

        spec.field_priorities = field_priorities
        spec.is_draft = is_draft
        
        if is_draft:
            spec.draft_saved_at = timezone.now()
        
        spec.save()
        
        # Check if it's a draft or final submission
        if is_draft:
            messages.success(request, 'Draft saved successfully!')
            return redirect('view_spec', pk=spec.pk)
        else:
            messages.success(request, 'Specification updated successfully!')
            return redirect("view_spec", pk=spec.pk)

    return render(request, "spec_form_page1.html", {"spec": spec})


# Column keys the register may be sorted by, mapped to their ORM ordering.
# Anything not in here is ignored, so a hand-edited query string cannot inject
# an ordering expression.
SPEC_SORT_FIELDS = {
    'umdns_number': 'umdns_number',
    'umdns_term': 'umdns_term',
    'status': 'is_draft',
    'created': 'created_at',
}
SPEC_SORT_DEFAULT = 'created'
SPEC_PAGE_SIZE = 25


def spec_list(request):
    """Display list of all specifications with search, filter, sort and paging."""
    # Get query parameters
    query = request.GET.get('q', '').strip()
    show_drafts = request.GET.get('drafts', '').lower() == 'true'
    sort = request.GET.get('sort', SPEC_SORT_DEFAULT)
    direction = request.GET.get('dir', 'desc')

    if sort not in SPEC_SORT_FIELDS:
        sort = SPEC_SORT_DEFAULT
    if direction not in ('asc', 'desc'):
        direction = 'desc'

    # Start with all specs
    specs = Specification.objects.all()

    # Filter by draft status if requested
    if show_drafts:
        specs = specs.filter(is_draft=True)

    # Filter by search query
    if query:
        specs = specs.filter(
            Q(umdns_number__icontains=query) |
            Q(umdns_term__icontains=query) |
            Q(manufacturer_name__icontains=query) |
            Q(brand__icontains=query) |
            Q(model_name__icontains=query)
        )

    # Apply the chosen ordering, newest first by default. pk is a stable
    # tie-breaker so paging cannot show the same record on two pages.
    order = SPEC_SORT_FIELDS[sort]
    if direction == 'desc':
        order = '-' + order
    specs = specs.order_by(order, '-pk')

    total_count = specs.count()
    page = Paginator(specs, SPEC_PAGE_SIZE).get_page(request.GET.get('page'))

    # Query string carrying the current filters, for links that change only
    # one parameter (sort headers, page links).
    base_params = request.GET.copy()
    for key in ('page', 'sort', 'dir'):
        base_params.pop(key, None)

    context = {
        'specs': page.object_list,
        'page_obj': page,
        'paginator': page.paginator,
        'total_count': total_count,
        'query': query,
        'show_drafts': show_drafts,
        'sort': sort,
        'direction': direction,
        'base_query': base_params.urlencode(),
    }

    return render(request, 'spec_list.html', context)


def view_spec(request, pk):
    """Display a single specification in detail."""
    spec = get_object_or_404(Specification, pk=pk)
    return render(request, "view_spec.html", {"spec": spec})


def delete_spec(request, pk):
    """
    Delete a specification with confirmation.
    
    GET: Show confirmation page
    POST: Perform deletion and redirect to list
    """
    spec = get_object_or_404(Specification, pk=pk)
    
    if request.method == "POST":
        spec.delete()
        messages.success(request, 'Specification deleted successfully!')
        return redirect("spec_list")
    
    return render(request, "delete_spec.html", {"spec": spec})

def export_spec_to_excel(request, pk):
    """Export a single specification to Excel format."""
    spec = get_object_or_404(Specification, pk=pk)
    
    # Create workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "Technical Specification"
    
    # Define styles
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF", size=12)
    section_fill = PatternFill(start_color="DCE6F1", end_color="DCE6F1", fill_type="solid")
    section_font = Font(bold=True, size=11)
    
    row = 1
    
    # Helper function to add section header
    def add_section_header(title, start_row):
        ws.merge_cells(f'A{start_row}:B{start_row}')
        cell = ws[f'A{start_row}']
        cell.value = title
        cell.fill = section_fill
        cell.font = section_font
        cell.alignment = Alignment(horizontal='left', vertical='center')
        return start_row + 1
    
    # Helper function to add field
    def add_field(label, value, start_row):
        ws[f'A{start_row}'] = label
        ws[f'B{start_row}'] = value if value else ""
        ws[f'A{start_row}'].font = Font(bold=True)
        return start_row + 1
    
    # Title
    ws.merge_cells(f'A{row}:B{row}')
    title_cell = ws[f'A{row}']
    title_cell.value = "Technical Specification Form"
    title_cell.fill = header_fill
    title_cell.font = header_font
    title_cell.alignment = Alignment(horizontal='center', vertical='center')
    row += 2
    
    # General Information
    row = add_section_header("General Information", row)
    row = add_field("UMDNS Number", spec.umdns_number, row)
    row = add_field("UMDNS Term", spec.umdns_term, row)
    row = add_field("Total Quantity", spec.total_quantity, row)
    row = add_field("Location Quantity", spec.location_quantity, row)
    row = add_field("Description", spec.description, row)
    row = add_field("Remarks", spec.general_remarks, row)
    row += 1
    
    # Device Information
    row = add_section_header("Device Information", row)
    row = add_field("Manufacturer Name", spec.manufacturer_name, row)
    row = add_field("Brand", spec.brand, row)
    row = add_field("Model Name", spec.model_name, row)
    row = add_field("Year of First Production", spec.year_first_production, row)
    row = add_field("Expected End-of-Life (EOL)", spec.expected_eol, row)
    row = add_field("Brochure", spec.brochure, row)
    row = add_field("Instruction for Use", spec.instruction_for_use, row)
    row = add_field("Model Picture", spec.model_picture, row)
    row = add_field("Country of Manufacture", spec.country_of_manufacture, row)

    if spec.has_mda:
        row = add_field("MDA License", spec.mda_license, row)
    if spec.has_fda:
        row = add_field("FDA Clearance", spec.fda_clearance, row)
    if spec.has_nea:
        row = add_field("NEA Standards", spec.nea_standards, row)
    if spec.has_moh:
        row = add_field("MOH Guidelines", spec.moh_guidelines, row)
    if spec.has_auth_letter:
        row = add_field("Authorization Letter", spec.auth_letter, row)
    
    row = add_field("Device Remarks", spec.device_remarks, row)
    row += 1
    
    # Custom Fields
    if spec.custom_fields:
        row = add_section_header("Additional Custom Fields", row)
        for field in spec.custom_fields:
            row = add_field(field.get('name', ''), field.get('value', ''), row)
        row += 1
    
    # Clinical Applications
    if spec.clinical_applications:
        row = add_section_header("Clinical Applications/Procedures", row)
        for app in spec.clinical_applications:
            row = add_field(app.get('name', ''), app.get('value', ''), row)
        row = add_field("Clinical Remarks", spec.clinical_remarks, row)
        row += 1
    
    # Components (with proper hierarchy)
    if spec.components:
        row = add_section_header("Components & Specifications", row)
        
        for component in spec.components:
            # Main Component
            component_name = component.get('name', 'Unnamed Component')
            row = add_field(component_name, "", row)
            
            # Component's own specifications
            if component.get('specifications'):
                for spec_item in component['specifications']:
                    spec_name = spec_item.get('name', '')
                    spec_value = spec_item.get('value', '')
                    row = add_field(f"  {spec_name}", spec_value, row)
            
            # Sub-components
            if component.get('subcomponents'):
                for subcomp in component['subcomponents']:
                    subcomp_name = subcomp.get('name', 'Unnamed Sub-component')
                    row = add_field(f"  {subcomp_name}", "", row)
                    
                    # Sub-component's specifications
                    if subcomp.get('specifications'):
                        for sub_spec in subcomp['specifications']:
                            sub_spec_name = sub_spec.get('name', '')
                            sub_spec_value = sub_spec.get('value', '')
                            row = add_field(f"    {sub_spec_name}", sub_spec_value, row)
                    
                    # Sub-sub-components
                    if subcomp.get('subsubcomponents'):
                        for subsubcomp in subcomp['subsubcomponents']:
                            subsubcomp_name = subsubcomp.get('name', 'Unnamed Sub-sub-component')
                            row = add_field(f"    {subsubcomp_name}", "", row)
                            
                            # Sub-sub-component's specifications
                            if subsubcomp.get('specifications'):
                                for subsub_spec in subsubcomp['specifications']:
                                    subsub_spec_name = subsub_spec.get('name', '')
                                    subsub_spec_value = subsub_spec.get('value', '')
                                    row = add_field(f"      {subsub_spec_name}", subsub_spec_value, row)
            
            # Add spacing between main components
            row += 1
        
        row += 1
    
    # Accessories
    if spec.accessories_required:
        row = add_section_header("Accessories Required", row)
        for accessory in spec.accessories_required:
            row = add_field(accessory.get('name', ''), accessory.get('value', ''), row)
        row = add_field("Accessories Remarks", spec.accessories_remarks, row)
        row += 1
    
    # Start-up Consumables
    if spec.startup_consumables:
        row = add_section_header("Start-Up Consumables", row)
        for consumable in spec.startup_consumables:
            row = add_field(consumable.get('name', ''), consumable.get('value', ''), row)
        row = add_field("Startup Consumables Remarks", spec.startup_consumables_remarks, row)
        row += 1
    
    # Physical Attributes
    row = add_section_header("Device Physical Attributes", row)
    row = add_field("Cleaning Instruction", spec.cleaning_instruction, row)
    row = add_field("Product Demo Available", spec.product_demo_available, row)
    row = add_field("Device Dimension (W×D×H)", spec.device_dimension, row)
    row = add_field("Device Weight", spec.device_weight, row)
    row += 1

    # IT Requirements Section
    if spec.has_it_requirements:
        row = add_section_header("IT Requirements", row)
        
        if spec.has_interface_system:
            row = add_field("Interface with Information System", spec.interface_system, row)
        if spec.has_dicom:
            row = add_field("Compatibility with DICOM", spec.dicom, row)
        if spec.has_networking:
            row = add_field("Type of Networking/Connectivity Interface", spec.networking, row)
        if spec.has_middleware:
            row = add_field("Compatible Data Management System (Middleware)", spec.middleware, row)
            if spec.has_comm_protocol:
                row = add_field("  Communication Protocol", spec.comm_protocol, row)
        if spec.has_data_port:
            row = add_field("Data Port", spec.data_port, row)
        if spec.has_upgradeable:
            row = add_field("System Upgradeable in Future", spec.upgradeable, row)
        if spec.has_remote_support:
            row = add_field("Remote Support Capability", spec.remote_support, row)
        
        # Cybersecurity Subsection
        if spec.has_cybersecurity:
            row += 1
            ws.merge_cells(f'A{row}:B{row}')
            subsection_cell = ws[f'A{row}']
            subsection_cell.value = "Cybersecurity Considerations"
            subsection_cell.font = Font(bold=True, size=10, italic=True)
            subsection_cell.alignment = Alignment(horizontal='left', vertical='center')
            row += 1
            
            if spec.has_software_version:
                row = add_field("Installation of Current Release Software Version", spec.software_version, row)
            if spec.has_antivirus:
                row = add_field("Anti-malware or Anti-virus", spec.antivirus, row)
            if spec.has_mds2:
                row = add_field("MDS2 (Manufacturer Disclosure Statement)", spec.mds2, row)
            if spec.has_deactivation:
                row = add_field("Deactivation of Open Communication Channels", spec.deactivation, row)
            if spec.has_security_measures:
                row = add_field("Confidentiality and Security Measures", spec.security_measures, row)
        
        if spec.it_requirements_remarks:
            row = add_field("IT Requirements Remarks", spec.it_requirements_remarks, row)
        
        row += 1
    
    # AI Capabilities Section
    if spec.has_ai_capabilities:
        row = add_section_header("Artificial Intelligence (AI) Capabilities", row)
        
        if spec.has_ai_capability_field:
            row = add_field("Does the equipment include any AI Capability?", spec.ai_capability_field, row)
        if spec.has_ai_intended_use:
            row = add_field("What is the AI capability intended to assist with?", spec.ai_intended_use, row)
        if spec.has_ai_patient_impact:
            row = add_field("Does the AI Capability have High or Low impact on Patient Care?", spec.ai_patient_impact, row)
        if spec.has_ai_risk_classification:
            row = add_field("Is this equipment classified as high-risk or low-risk?", spec.ai_risk_classification, row)
        if spec.has_ai_embedded:
            row = add_field("Are AI capabilities embedded or require third party applications?", spec.ai_embedded, row)
        
        if spec.ai_capabilities_remarks:
            row = add_field("AI Capabilities Remarks", spec.ai_capabilities_remarks, row)
        
        row += 1
    
    # Medical Gases Outlet Section
    if spec.has_medical_gases:
        row = add_section_header("Medical Gases Outlet", row)
        
        if spec.medical_gases:
            for gas in spec.medical_gases:
                gas_name = gas.get('name', 'Gas Type')
                gas_value = gas.get('value', '')
                row = add_field(gas_name, gas_value, row)
        
        if spec.medical_gases_remarks:
            row = add_field("Medical Gases Remarks", spec.medical_gases_remarks, row)
        
        row += 1
    
    # Room Requirements Section
    if spec.has_room_requirements:
        row = add_section_header("Room Requirements", row)
        
        if spec.has_shop_drawing:
            row = add_field("Shop Drawing", spec.shop_drawing, row)
        if spec.has_pe_certification:
            row = add_field("PE Certification for floor/ceiling loading", spec.pe_certification, row)
        if spec.has_unistruct:
            row = add_field("Unistruct (ceiling-beam support) and Pendant Bracket", spec.unistruct, row)
        if spec.has_builder_work_assessment:
            row = add_field("Assessment of builder work requirement", spec.builder_work_assessment, row)
        if spec.has_ceiling_height:
            row = add_field("Minimum Ceiling Height, m", spec.ceiling_height, row)
        
        if spec.has_warning_light:
            row = add_field("Wall-Mounted Warning Light", spec.warning_light, row)
            if spec.has_warning_light_dimensions:
                row = add_field("    Dimensions (H × W × D, mm)", spec.warning_light_dimensions, row)
            if spec.has_lighting_level:
                row = add_field("    White Light Level", spec.lighting_level_white, row)
                row = add_field("    Red Light Level", spec.lighting_level_red, row)
            if spec.has_light_installation:
                row = add_field("    Support Frames and Plates", spec.light_installation_frames, row)
                row = add_field("    Access for Replacement", spec.light_installation_access, row)
        
        if spec.has_av_system:
            row = add_field("Audio/Video Communication System", spec.av_system, row)
        
        row = add_field("Room Temperature", spec.room_temperature, row)
        row = add_field("Room Humidity", spec.room_humidity, row)
        row = add_field("Other Requirements", spec.room_other_requirements, row)
        
        if spec.room_requirements_remarks:
            row = add_field("Room Requirements Remarks", spec.room_requirements_remarks, row)
        
        row += 1

    # Adjust column widths
    ws.column_dimensions['A'].width = 40
    ws.column_dimensions['B'].width = 60
    
    # Prepare response
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    filename = f"Technical_Spec_{spec.manufacturer_name}_{spec.model_name}.xlsx"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    
    wb.save(response)
    return response

def spec_history(request, pk):
    """Display version history for a specification"""
    spec = get_object_or_404(Specification, pk=pk)
    history = spec.history.all()
    
    return render(request, 'spec_history.html', {
        'spec': spec,
        'history': history
    })

def view_version(request, pk, history_id):
    """View a specific historical version"""
    spec = get_object_or_404(Specification, pk=pk)
    historical_spec = spec.history.get(history_id=history_id)
    
    return render(request, 'view_spec.html', {
        'spec': historical_spec,
        'is_historical': True,
        'history_date': historical_spec.history_date
    })

def restore_version(request, pk, history_id):
    """Restore a specific historical version"""
    if request.method == 'POST':
        spec = get_object_or_404(Specification, pk=pk)
        old_version = spec.history.get(history_id=history_id)
        
        # Restore all fields from old version
        old_version.instance.save()
        
        messages.success(request, f'Restored version from {old_version.history_date.strftime("%B %d, %Y at %H:%M")}')
        return redirect('view_spec', pk=spec.pk)
    
    return redirect('spec_history', pk=pk)