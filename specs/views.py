"""
Views for managing technical specifications for medical equipment.
Supports CRUD operations, draft saving, and dynamic field structures.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.db.models import Q
from django.utils import timezone
from .models import Specification
import json


def spec_form_page1(request):
    """
    Create a new technical specification.
    
    Supports both draft saves (AJAX) and final submissions.
    Custom fields, clinical applications, accessories, and components are handled as JSON.
    
    POST with 'save_as_draft=true' returns JSON, otherwise redirects to view page.
    """
    if request.method == "POST":
        is_draft = request.POST.get('save_as_draft') == 'true'
        
        # Collect custom fields as JSON array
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
        
        # Collect accessories required
        accessories_required = []
        accessories_field_names = request.POST.getlist('accessories_field_name[]')
        accessories_field_values = request.POST.getlist('accessories_field_value[]')
        
        for name, value in zip(accessories_field_names, accessories_field_values):
            if name and value:
                accessories_required.append({'name': name, 'value': value})

        # Collect startup consumables
        startup_consumables = []
        startup_field_names = request.POST.getlist('startup_field_name[]')
        startup_field_values = request.POST.getlist('startup_field_value[]')
        
        for name, value in zip(startup_field_names, startup_field_values):
            if name and value:
                startup_consumables.append({'name': name, 'value': value})
        
        # Parse component hierarchy from JSON
        components_json = request.POST.get('components_data', '[]')
        try:
            components = json.loads(components_json) if components_json else []
        except json.JSONDecodeError:
            components = []
        
        # Create specification
        spec = Specification.objects.create(
            umdns_number=request.POST.get("umdns_number") or 0,
            umdns_term=request.POST.get("umdns_term") or "",
            total_quantity=request.POST.get("total_quantity") or 0,
            location_quantity=request.POST.get("location_quantity") or "",
            description=request.POST.get("description") or "",
            general_remarks=request.POST.get("general_remarks", ""),
            manufacturer_name=request.POST.get("manufacturer_name") or "",
            brand=request.POST.get("brand") or "",
            model_name=request.POST.get("model_name") or "",
            year_first_production=request.POST.get("year_first_production") or "",
            expected_eol=request.POST.get("expected_eol") or "",
            brochure=request.POST.get("brochure") or "",
            instruction_for_use=request.POST.get("instruction_for_use") or "",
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
            components=components if components else None,
            cleaning_instruction=request.POST.get("cleaning_instruction", ""),
            product_demo_available=request.POST.get("product_demo_available", ""),
            clinical_remarks=request.POST.get("clinical_remarks", ""),
            accessories_required=accessories_required if accessories_required else None,
            accessories_remarks=request.POST.get("accessories_remarks", ""),
            startup_consumables=startup_consumables if startup_consumables else None,
            startup_consumables_remarks=request.POST.get("startup_consumables_remarks", ""),
            device_dimension=request.POST.get("device_dimension", ""),
            device_weight=request.POST.get("device_weight", ""),
            is_draft=is_draft,
            draft_saved_at=timezone.now() if is_draft else None,
        )
        
        if is_draft:
            # Return JSON for AJAX draft save
            return JsonResponse({
                'success': True,
                'spec_id': spec.pk,
                'message': 'Draft saved successfully',
                'saved_at': spec.draft_saved_at.strftime('%H:%M:%S')
            })
        else:
            # Redirect to view page after final submission
            return redirect("view_spec", pk=spec.pk)

    return render(request, "spec_form_page1.html", {"spec": None})


def spec_form_page1_edit(request, spec_id):
    """
    Edit an existing specification.
    
    Same behavior as spec_form_page1 but updates existing record.
    Draft saves update draft_saved_at, final submissions clear is_draft flag.
    """
    spec = get_object_or_404(Specification, pk=spec_id)
    
    if request.method == "POST":
        is_draft = request.POST.get('save_as_draft') == 'true'
        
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
        
        # Collect accessories required
        accessories_required = []
        accessories_field_names = request.POST.getlist('accessories_field_name[]')
        accessories_field_values = request.POST.getlist('accessories_field_value[]')
        
        for name, value in zip(accessories_field_names, accessories_field_values):
            if name and value:
                accessories_required.append({'name': name, 'value': value})

        # Collect startup consumables
        startup_consumables = []
        startup_field_names = request.POST.getlist('startup_field_name[]')
        startup_field_values = request.POST.getlist('startup_field_value[]')
        
        for name, value in zip(startup_field_names, startup_field_values):
            if name and value:
                startup_consumables.append({'name': name, 'value': value})
        
        # Parse components
        components_json = request.POST.get('components_data', '[]')
        try:
            components = json.loads(components_json) if components_json else []
        except json.JSONDecodeError:
            components = []
        
        # Update all fields
        spec.umdns_number = request.POST.get("umdns_number") or 0
        spec.umdns_term = request.POST.get("umdns_term") or ""
        spec.total_quantity = request.POST.get("total_quantity") or 0
        spec.location_quantity = request.POST.get("location_quantity") or ""
        spec.description = request.POST.get("description") or ""
        spec.general_remarks = request.POST.get("general_remarks", "")
        spec.manufacturer_name = request.POST.get("manufacturer_name") or ""
        spec.brand = request.POST.get("brand") or ""
        spec.model_name = request.POST.get("model_name") or ""
        spec.year_first_production = request.POST.get("year_first_production") or ""
        spec.expected_eol = request.POST.get("expected_eol") or ""
        spec.brochure = request.POST.get("brochure") or ""
        spec.instruction_for_use = request.POST.get("instruction_for_use") or ""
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
        spec.components = components if components else None
        spec.cleaning_instruction = request.POST.get("cleaning_instruction", "")
        spec.product_demo_available = request.POST.get("product_demo_available", "")
        spec.accessories_required = accessories_required if accessories_required else None
        spec.accessories_remarks = request.POST.get("accessories_remarks", "")
        spec.startup_consumables = startup_consumables if startup_consumables else None
        spec.startup_consumables_remarks = request.POST.get("startup_consumables_remarks", "")
        spec.device_dimension = request.POST.get("device_dimension", "")
        spec.device_weight = request.POST.get("device_weight", "")
        spec.is_draft = is_draft
        
        if is_draft:
            spec.draft_saved_at = timezone.now()
        
        spec.save()
        
        if is_draft:
            return JsonResponse({
                'success': True,
                'spec_id': spec.pk,
                'message': 'Draft saved successfully',
                'saved_at': spec.draft_saved_at.strftime('%H:%M:%S')
            })
        else:
            spec.is_draft = False
            spec.save()
            return redirect("view_spec", pk=spec.pk)

    return render(request, "spec_form_page1.html", {"spec": spec})


def spec_list(request):
    """
    Display all specifications with search and draft filtering.
    
    Query params:
        q: Search by UMDNS number or term
        drafts: Set to 'true' to show only drafts
    """
    query = request.GET.get('q', '')
    show_drafts = request.GET.get('drafts', '') == 'true'
    
    # Build query with search
    if query:
        specs = Specification.objects.filter(
            Q(umdns_number__icontains=query) | 
            Q(umdns_term__icontains=query)
        ).order_by('-created_at')
    else:
        specs = Specification.objects.all().order_by('-created_at')
    
    # Apply draft filter if requested
    if show_drafts:
        specs = specs.filter(is_draft=True)
    
    return render(request, "spec_list.html", {
        "specs": specs,
        "query": query,
        "show_drafts": show_drafts
    })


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
        return redirect("spec_list")
    
    return render(request, "delete_spec.html", {"spec": spec})