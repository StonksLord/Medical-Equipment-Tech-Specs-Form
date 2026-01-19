from django.db import models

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
    brochure = models.CharField(max_length=255)
    instruction_for_use = models.CharField(max_length=255)
    
    # Optional fields with toggles
    has_mda = models.BooleanField(default=False)
    mda_license = models.CharField(max_length=255, blank=True, default='')
    has_fda = models.BooleanField(default=False)
    fda_clearance = models.CharField(max_length=255, blank=True, default='')
    has_nea = models.BooleanField(default=False)
    nea_standards = models.CharField(max_length=255, blank=True, default='')
    has_moh = models.BooleanField(default=False)
    moh_guidelines = models.CharField(max_length=255, blank=True, default='')
    has_auth_letter = models.BooleanField(default=False)
    auth_letter = models.CharField(max_length=255, blank=True, default='')
    
    # Changed from ImageField to CharField
    model_picture = models.CharField(max_length=500, blank=True, default='')
    
    # Custom fields and clinical applications stored as JSON
    custom_fields = models.JSONField(null=True, blank=True)
    clinical_applications = models.JSONField(null=True, blank=True)
    
    device_remarks = models.TextField(blank=True, default='')
    clinical_remarks = models.TextField(blank=True, default='')
    
    components = models.JSONField(null=True, blank=True)
    cleaning_instruction = models.TextField(blank=True, default='')
    product_demo_available = models.TextField(blank=True, default='')

    accessories_required = models.JSONField(null=True, blank=True)
    accessories_remarks = models.TextField(blank=True)

    startup_consumables = models.JSONField(null=True, blank=True)
    startup_consumables_remarks = models.TextField(blank=True)

    device_dimension = models.CharField(max_length=255, blank=True)
    device_weight = models.CharField(max_length=255, blank=True)
    
    comparison_table_data = models.JSONField(null=True, blank=True)

    is_draft = models.BooleanField(default=True)
    draft_saved_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.manufacturer_name} - {self.model_name}"