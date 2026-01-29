from django.db import models
from simple_history.models import HistoricalRecords

class Specification(models.Model):
    # Before First Section
    umdns_number = models.IntegerField()
    umdns_term = models.CharField(max_length=255)
    total_quantity = models.IntegerField()
    location_quantity = models.CharField(max_length=255)
    description = models.TextField()
    general_remarks = models.TextField(blank=True, default='')
    
    # Device Information
    manufacturer_name = models.CharField(max_length=255)
    brand = models.CharField(max_length=255)
    model_name = models.CharField(max_length=255)
    year_first_production = models.CharField(max_length=100)
    expected_eol = models.CharField(max_length=100)
    brochure = models.TextField(blank=True, default='')
    instruction_for_use = models.TextField(blank=True, default='')
    model_picture = models.TextField(blank=True, default='')
    country_of_manufacture = models.CharField(max_length=255, blank=True, null=True)
    
    # Optional fields with toggles
    has_mda = models.BooleanField(default=False)
    mda_license = models.TextField(blank=True, default='') 
    has_fda = models.BooleanField(default=False)
    fda_clearance = models.TextField(blank=True, default='')
    has_nea = models.BooleanField(default=False)
    nea_standards = models.TextField(blank=True, default='')
    has_moh = models.BooleanField(default=False)
    moh_guidelines = models.TextField(blank=True, default='')
    has_auth_letter = models.BooleanField(default=False)
    auth_letter = models.TextField(blank=True, default='')
    
    # Custom fields and clinical applications stored as JSON
    custom_fields = models.JSONField(null=True, blank=True)
    clinical_applications = models.JSONField(null=True, blank=True)
    
    device_remarks = models.TextField(blank=True, default='')
    clinical_remarks = models.TextField(blank=True, default='')
    
    components = models.JSONField(null=True, blank=True)
    cleaning_instruction = models.TextField(blank=True, default='')
    product_demo_available = models.TextField(blank=True, default='')

    accessories_required = models.JSONField(null=True, blank=True)
    accessories_remarks = models.TextField(blank=True, default='')

    startup_consumables = models.JSONField(null=True, blank=True)
    startup_consumables_remarks = models.TextField(blank=True, default='')

    device_dimension = models.CharField(max_length=255, blank=True, default='')
    device_weight = models.CharField(max_length=255, blank=True, default='')
    
    comparison_table_data = models.JSONField(null=True, blank=True)
    field_priorities = models.JSONField(null=True, blank=True, default=dict)

    is_draft = models.BooleanField(default=True)
    draft_saved_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # IT Requirements Section
    has_it_requirements = models.BooleanField(default=False)
    has_interface_system = models.BooleanField(default=False)
    interface_system = models.TextField(blank=True, null=True)
    has_dicom = models.BooleanField(default=False)
    dicom = models.TextField(blank=True, null=True)
    has_networking = models.BooleanField(default=False)
    networking = models.TextField(blank=True, null=True)
    has_middleware = models.BooleanField(default=False)
    middleware = models.TextField(blank=True, null=True)
    has_comm_protocol = models.BooleanField(default=False)
    comm_protocol = models.TextField(blank=True, null=True)
    has_data_port = models.BooleanField(default=False)
    data_port = models.TextField(blank=True, null=True)
    has_upgradeable = models.BooleanField(default=False)
    upgradeable = models.TextField(blank=True, null=True)
    has_remote_support = models.BooleanField(default=False)
    remote_support = models.TextField(blank=True, null=True)

    # Cybersecurity Subsection
    has_cybersecurity = models.BooleanField(default=False)
    has_software_version = models.BooleanField(default=False)
    software_version = models.TextField(blank=True, null=True)
    has_antivirus = models.BooleanField(default=False)
    antivirus = models.TextField(blank=True, null=True)
    has_mds2 = models.BooleanField(default=False)
    mds2 = models.TextField(blank=True, null=True)
    has_deactivation = models.BooleanField(default=False)
    deactivation = models.TextField(blank=True, null=True)
    has_security_measures = models.BooleanField(default=False)
    security_measures = models.TextField(blank=True, null=True)

    it_requirements_remarks = models.TextField(blank=True, null=True)

    # AI Capabilities Section
    has_ai_capabilities = models.BooleanField(default=False)
    has_ai_capability_field = models.BooleanField(default=False)
    ai_capability_field = models.TextField(blank=True, null=True)
    has_ai_intended_use = models.BooleanField(default=False)
    ai_intended_use = models.TextField(blank=True, null=True)
    has_ai_patient_impact = models.BooleanField(default=False)
    ai_patient_impact = models.TextField(blank=True, null=True)
    has_ai_risk_classification = models.BooleanField(default=False)
    ai_risk_classification = models.TextField(blank=True, null=True)
    has_ai_embedded = models.BooleanField(default=False)
    ai_embedded = models.TextField(blank=True, null=True)
    
    ai_capabilities_remarks = models.TextField(blank=True, null=True)

    # Medical Gases Outlet Section
    has_medical_gases = models.BooleanField(default=False)
    medical_gases = models.JSONField(default=list, blank=True, null=True)
    medical_gases_remarks = models.TextField(blank=True, null=True)

    # Room Requirements Section
    has_room_requirements = models.BooleanField(default=False)
    
    # Shop Drawing
    has_shop_drawing = models.BooleanField(default=False)
    shop_drawing = models.TextField(blank=True, null=True)
    
    # PE Certification
    has_pe_certification = models.BooleanField(default=False)
    pe_certification = models.TextField(blank=True, null=True)
    
    # Unistruct
    has_unistruct = models.BooleanField(default=False)
    unistruct = models.TextField(blank=True, null=True)
    
    # Assessment of builder work
    has_builder_work_assessment = models.BooleanField(default=False)
    builder_work_assessment = models.TextField(blank=True, null=True)
    
    # Minimum Ceiling Height
    has_ceiling_height = models.BooleanField(default=False)
    ceiling_height = models.TextField(blank=True, null=True)
    
    # Wall-Mounted Warning Light
    has_warning_light = models.BooleanField(default=False)
    warning_light = models.TextField(blank=True, null=True)
    has_warning_light_dimensions = models.BooleanField(default=False)
    warning_light_dimensions = models.TextField(blank=True, null=True)
    has_lighting_level = models.BooleanField(default=False)
    lighting_level_white = models.TextField(blank=True, null=True)
    lighting_level_red = models.TextField(blank=True, null=True)
    has_light_installation = models.BooleanField(default=False)
    light_installation_frames = models.TextField(blank=True, null=True)
    light_installation_access = models.TextField(blank=True, null=True)
    
    # Audio/Video Communication System
    has_av_system = models.BooleanField(default=False)
    av_system = models.TextField(blank=True, null=True)
    
    # Required fields (no toggles)
    room_temperature = models.TextField(blank=True, null=True)
    room_humidity = models.TextField(blank=True, null=True)
    room_other_requirements = models.TextField(blank=True, null=True)
    
    room_requirements_remarks = models.TextField(blank=True, null=True)

    history = HistoricalRecords()
    
    class Meta:
        ordering = ['-updated_at']
    
    def __str__(self):
        return f"{self.manufacturer_name} - {self.model_name}"