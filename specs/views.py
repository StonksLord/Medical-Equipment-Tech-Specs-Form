from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from .models import Specification
import json

def spec_form_page1(request):
    """Single page for creating new specifications"""
    if request.method == "POST":
        # Collect custom fields
        custom_fields = []
        custom_field_names = request.POST.getlist('custom_field_name[]')
        custom_field_values = request.POST.getlist('custom_field_value[]')
        
        for name, value in zip(custom_field_names, custom_field_values):
            if name and value:
                custom_fields.append({'name': name, 'value': value})
        
        # Collect clinical applications
        clinical_applications = []
        clinical_field_names = request.POST.getlist('clinical_field_name[]')
        clinical_field_values = request.POST.getlist('clinical_field_value[]')
        
        for name, value in zip(clinical_field_names, clinical_field_values):
            if name and value:
                clinical_applications.append({'name': name, 'value': value})
        
        # Get components data from hidden input
        components_json = request.POST.get('components_data', '[]')
        try:
            components = json.loads(components_json) if components_json else []
        except json.JSONDecodeError:
            components = []
        
        # Create new specification with all data
        spec = Specification.objects.create(
            umdns_number=request.POST.get("umdns_number"),
            umdns_term=request.POST.get("umdns_term"),
            total_quantity=request.POST.get("total_quantity"),
            location_quantity=request.POST.get("location_quantity"),
            description=request.POST.get("description"),
            general_remarks=request.POST.get("general_remarks", ""),
            manufacturer_name=request.POST.get("manufacturer_name"),
            brand=request.POST.get("brand"),
            model_name=request.POST.get("model_name"),
            year_first_production=request.POST.get("year_first_production"),
            expected_eol=request.POST.get("expected_eol"),
            brochure=request.POST.get("brochure"),
            instruction_for_use=request.POST.get("instruction_for_use"),
            device_remarks=request.POST.get("device_remarks", ""),
            has_mda="has_mda" in request.POST,
            mda_license=request.POST.get("mda_license", ""),
            has_fda="has_fda" in request.POST,
            fda_clearance=request.POST.get("fda_clearance", ""),
            has_nea="has_nea" in request.POST,
            nea_standards=request.POST.get("nea_standards", ""),
            has_moh="has_moh" in request.POST,
            moh_guidelines=request.POST.get("moh_guidelines", ""),
            has_auth_letter="has_auth_letter" in request.POST,
            auth_letter=request.POST.get("auth_letter", ""),
            model_picture=request.POST.get("model_picture", ""),
            custom_fields=custom_fields if custom_fields else None,
            clinical_applications=clinical_applications if clinical_applications else None,
            clinical_remarks=request.POST.get("clinical_remarks", ""),
            # Page 2 fields now included
            components=components if components else None,
            cleaning_instruction=request.POST.get("cleaning_instruction", ""),
            product_demo_available=request.POST.get("product_demo_available", ""),
        )
        
        # Go directly to view page after creation
        return redirect("view_spec", pk=spec.pk)

    return render(request, "spec_form_page1.html", {"spec": None})


def spec_form_page1_edit(request, spec_id):
    """Single page for editing existing specifications"""
    spec = get_object_or_404(Specification, pk=spec_id)
    
    if request.method == "POST":
        # Collect custom fields
        custom_fields = []
        custom_field_names = request.POST.getlist('custom_field_name[]')
        custom_field_values = request.POST.getlist('custom_field_value[]')
        
        for name, value in zip(custom_field_names, custom_field_values):
            if name and value:
                custom_fields.append({'name': name, 'value': value})
        
        # Collect clinical applications
        clinical_applications = []
        clinical_field_names = request.POST.getlist('clinical_field_name[]')
        clinical_field_values = request.POST.getlist('clinical_field_value[]')
        
        for name, value in zip(clinical_field_names, clinical_field_values):
            if name and value:
                clinical_applications.append({'name': name, 'value': value})
        
        # Get components data from hidden input
        components_json = request.POST.get('components_data', '[]')
        try:
            components = json.loads(components_json) if components_json else []
        except json.JSONDecodeError:
            components = []
        
        # Update all fields
        spec.umdns_number = request.POST.get("umdns_number")
        spec.umdns_term = request.POST.get("umdns_term")
        spec.total_quantity = request.POST.get("total_quantity")
        spec.location_quantity = request.POST.get("location_quantity")
        spec.description = request.POST.get("description")
        spec.general_remarks = request.POST.get("general_remarks", "")
        spec.manufacturer_name = request.POST.get("manufacturer_name")
        spec.brand = request.POST.get("brand")
        spec.model_name = request.POST.get("model_name")
        spec.year_first_production = request.POST.get("year_first_production")
        spec.expected_eol = request.POST.get("expected_eol")
        spec.brochure = request.POST.get("brochure")
        spec.instruction_for_use = request.POST.get("instruction_for_use")
        spec.device_remarks = request.POST.get("device_remarks", "")
        spec.has_mda = "has_mda" in request.POST
        spec.mda_license = request.POST.get("mda_license", "")
        spec.has_fda = "has_fda" in request.POST
        spec.fda_clearance = request.POST.get("fda_clearance", "")
        spec.has_nea = "has_nea" in request.POST
        spec.nea_standards = request.POST.get("nea_standards", "")
        spec.has_moh = "has_moh" in request.POST
        spec.moh_guidelines = request.POST.get("moh_guidelines", "")
        spec.has_auth_letter = "has_auth_letter" in request.POST
        spec.auth_letter = request.POST.get("auth_letter", "")
        spec.model_picture = request.POST.get("model_picture", "")
        spec.custom_fields = custom_fields if custom_fields else None
        spec.clinical_applications = clinical_applications if clinical_applications else None
        spec.clinical_remarks = request.POST.get("clinical_remarks", "")
        # Page 2 fields
        spec.components = components if components else None
        spec.cleaning_instruction = request.POST.get("cleaning_instruction", "")
        spec.product_demo_available = request.POST.get("product_demo_available", "")
        spec.save()
        
        # Go directly to view page after editing
        return redirect("view_spec", pk=spec.pk)

    return render(request, "spec_form_page1.html", {"spec": spec})


# Keep these views as they are
def spec_list(request):
    """View all specifications with search functionality"""
    query = request.GET.get('q', '')
    
    if query:
        specs = Specification.objects.filter(
            Q(umdns_number__icontains=query) | 
            Q(umdns_term__icontains=query)
        ).order_by('-created_at')
    else:
        specs = Specification.objects.all().order_by('-created_at')
    
    return render(request, "spec_list.html", {
        "specs": specs,
        "query": query
    })

def view_spec(request, pk):
    spec = get_object_or_404(Specification, pk=pk)
    return render(request, "view_spec.html", {"spec": spec})

def delete_spec(request, pk):
    """Delete a specification"""
    spec = get_object_or_404(Specification, pk=pk)
    
    if request.method == "POST":
        spec.delete()
        return redirect("spec_list")
    
    return render(request, "delete_spec.html", {"spec": spec})