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

    history = HistoricalRecords()
    
    class Meta:
        ordering = ['-updated_at']
    
    def __str__(self):
        return f"{self.manufacturer_name} - {self.model_name}"