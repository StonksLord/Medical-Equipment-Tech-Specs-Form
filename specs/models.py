from django.db import models

class Specification(models.Model):
    # Before first section
    umdns_number = models.IntegerField()  # Remove unique=True
    umdns_term = models.CharField(max_length=255)
    total_quantity = models.IntegerField()
    location_quantity = models.CharField(max_length=255)
    description = models.TextField()
    general_remarks = models.TextField(blank=True, null=True)
    
    # Device Information
    manufacturer_name = models.CharField(max_length=255)
    brand = models.CharField(max_length=255)
    model_name = models.CharField(max_length=255)
    year_first_production = models.CharField(max_length=50)
    expected_eol = models.CharField(max_length=50)
    brochure = models.CharField(max_length=255)
    instruction_for_use = models.CharField(max_length=255)
    device_remarks = models.TextField(blank=True, null=True)
    
    # Optional fields
    has_mda = models.BooleanField(default=False)
    mda_license = models.CharField(max_length=255, blank=True, null=True)
    has_fda = models.BooleanField(default=False)
    fda_clearance = models.CharField(max_length=255, blank=True, null=True)
    has_nea = models.BooleanField(default=False)
    nea_standards = models.CharField(max_length=255, blank=True, null=True)
    has_moh = models.BooleanField(default=False)
    moh_guidelines = models.CharField(max_length=255, blank=True, null=True)
    has_auth_letter = models.BooleanField(default=False)
    auth_letter = models.CharField(max_length=255, blank=True, null=True)
    
    # File upload
    model_picture = models.ImageField(upload_to='specs/images/', blank=True, null=True)
    
    # Custom fields stored as JSON
    custom_fields = models.JSONField(blank=True, null=True)
    
    # Clinical Applications/Procedures
    clinical_applications = models.JSONField(blank=True, null=True)
    clinical_remarks = models.TextField(blank=True, null=True)
    
    # Components (Page 2)
    components = models.JSONField(blank=True, null=True)
    cleaning_instruction = models.TextField(blank=True, null=True)
    product_demo_available = models.TextField(blank=True, null=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.manufacturer_name} - {self.model_name}"
    
    class Meta:
        ordering = ['-created_at']