from django.contrib import admin
from django.utils.html import format_html
import json
from .models import Specification

@admin.register(Specification)
class SpecificationAdmin(admin.ModelAdmin):
    list_display = ('manufacturer_name', 'model_name', 'brand', 'created_at')
    list_filter = ('manufacturer_name', 'brand', 'created_at')
    search_fields = ('manufacturer_name', 'model_name', 'brand', 'umdns_term')
    readonly_fields = ('created_at', 'updated_at', 'formatted_components', 'formatted_custom_fields', 'formatted_clinical_apps')
    
    fieldsets = (
        ('General Information', {
            'fields': ('umdns_number', 'umdns_term', 'total_quantity', 'location_quantity', 'description', 'general_remarks')
        }),
        ('Device Details', {
            'fields': ('manufacturer_name', 'brand', 'model_name', 'year_first_production', 'expected_eol', 'brochure', 'instruction_for_use', 'model_picture', 'device_remarks')
        }),
        ('Regulatory Information', {
            'fields': (
                ('has_mda', 'mda_license'),
                ('has_fda', 'fda_clearance'),
                ('has_nea', 'nea_standards'),
                ('has_moh', 'moh_guidelines'),
                ('has_auth_letter', 'auth_letter')
            )
        }),
        ('Clinical Information', {
            'fields': ('formatted_custom_fields', 'formatted_clinical_apps', 'clinical_remarks')
        }),
        ('Components & Specifications', {
            'fields': ('formatted_components', 'cleaning_instruction', 'product_demo_available')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
        ('Comparison Data', {
            'fields': ('comparison_table_data',),
            'classes': ('collapse',)
        }),
    )
    
    def formatted_components(self, obj):
        if obj.components:
            return format_html('<pre>{}</pre>', json.dumps(obj.components, indent=2))
        return '-'
    formatted_components.short_description = 'Components (Formatted)'
    
    def formatted_custom_fields(self, obj):
        if obj.custom_fields:
            return format_html('<pre>{}</pre>', json.dumps(obj.custom_fields, indent=2))
        return '-'
    formatted_custom_fields.short_description = 'Custom Fields (Formatted)'
    
    def formatted_clinical_apps(self, obj):
        if obj.clinical_applications:
            return format_html('<pre>{}</pre>', json.dumps(obj.clinical_applications, indent=2))
        return '-'
    formatted_clinical_apps.short_description = 'Clinical Applications (Formatted)'