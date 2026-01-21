"""
Views for managing technical specifications for medical equipment.
Supports CRUD operations, draft saving, and dynamic field structures.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.db.models import Q
from django.utils import timezone
from django.contrib import messages

from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill

from .models import Specification
import json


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
            
            # Parse comparison table data
            comparison_data_raw = request.POST.get('comparison_table_data', '[]')
            print(f"🔍 Raw comparison data: {comparison_data_raw}")
            
            if comparison_data_raw and comparison_data_raw != '[]':
                comparison_table_data = json.loads(comparison_data_raw)
            else:
                comparison_table_data = []
                
        except json.JSONDecodeError as e:
            messages.error(request, f'Error parsing field data: {str(e)}')
            print(f"❌ JSON Parse Error: {str(e)}")
            print(f"❌ Raw data received: custom_fields={request.POST.get('custom_fields')}")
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
            spec.device_remarks = request.POST.get('device_remarks', '')
            spec.cleaning_instruction = request.POST.get('cleaning_instruction', '')
            spec.product_demo_available = request.POST.get('product_demo_available', '')
            spec.device_dimension = request.POST.get('device_dimension', '')
            spec.device_weight = request.POST.get('device_weight', '')
            spec.clinical_remarks = request.POST.get('clinical_remarks', '')
            spec.accessories_remarks = request.POST.get('accessories_remarks', '')
            spec.startup_consumables_remarks = request.POST.get('startup_consumables_remarks', '')
            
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
            
            # Set draft status
            spec.is_draft = is_draft
            
        else:
            # Create new spec
            umdns_number = safe_int(request.POST.get('umdns_number'))
            total_quantity = safe_int(request.POST.get('total_quantity'))
            
            # For drafts, allow empty required fields
            if not is_draft and (umdns_number is None or not request.POST.get('umdns_term')):
                messages.error(request, 'UMDNS Number and Term are required for final submission.')
                return redirect('spec_form_page1')
            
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
                is_draft=is_draft
            )
        
        # Set JSON fields (parsed earlier)
        spec.custom_fields = custom_fields
        spec.clinical_applications = clinical_applications
        spec.accessories_required = accessories_required
        spec.startup_consumables = startup_consumables
        spec.components = components
        spec.comparison_table_data = comparison_table_data
        
        # Update draft timestamp if saving as draft
        if is_draft:
            spec.draft_saved_at = timezone.now()
        
        spec.save()
        
        print(f"✅ Spec saved with ID: {spec.pk}")
        print(f"✅ Manufacturer: {spec.manufacturer_name}")
        print(f"✅ Brand: {spec.brand}")
        print(f"✅ Custom fields: {spec.custom_fields}")
        
        # Handle redirect for "Save & Leave"
        redirect_to = request.POST.get('redirect_to')
        if redirect_to:
            if is_draft:
                messages.success(request, '✓ Draft saved successfully!')
            else:
                messages.success(request, '✓ Specification completed successfully!')
            return redirect(redirect_to)
        
        # Success message and redirect
        if is_draft:
            messages.success(request, '✓ Draft saved successfully!')
            # Redirect back to edit page to preserve data
            return redirect('spec_form_page1_edit', spec_id=spec.pk)
        else:
            messages.success(request, '✓ Specification completed successfully!')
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
        
        # Collect custom fields (allow empty values)
        custom_fields = []
        custom_field_names = request.POST.getlist('custom_field_name[]')
        custom_field_values = request.POST.getlist('custom_field_value[]')
        
        for name, value in zip(custom_field_names, custom_field_values):
            if name:  # Only require name, value can be empty
                custom_fields.append({'name': name, 'value': value})
        
        # Collect clinical applications (allow empty values)
        clinical_applications = []
        clinical_field_names = request.POST.getlist('clinical_field_name[]')
        clinical_field_values = request.POST.getlist('clinical_field_value[]')
        
        for name, value in zip(clinical_field_names, clinical_field_values):
            if name:  # Only require name, value can be empty
                clinical_applications.append({'name': name, 'value': value})
        
        # Collect accessories required (allow empty values)
        accessories_required = []
        accessories_field_names = request.POST.getlist('accessories_field_name[]')
        accessories_field_values = request.POST.getlist('accessories_field_value[]')
        
        for name, value in zip(accessories_field_names, accessories_field_values):
            if name:  # Only require name, value can be empty
                accessories_required.append({'name': name, 'value': value})

        # Collect startup consumables (allow empty values)
        startup_consumables = []
        startup_field_names = request.POST.getlist('startup_field_name[]')
        startup_field_values = request.POST.getlist('startup_field_value[]')
        
        for name, value in zip(startup_field_names, startup_field_values):
            if name:  # Only require name, value can be empty
                startup_consumables.append({'name': name, 'value': value})
        
        # Parse components
        components_json = request.POST.get('components_data', '[]')
        try:
            components = json.loads(components_json) if components_json else []
        except json.JSONDecodeError:
            components = []
        
        # Get comparison table data
        comparison_data_raw = request.POST.get('comparison_table_data', '{}')
        try:
            comparison_data = json.loads(comparison_data_raw) if comparison_data_raw else {}
        except json.JSONDecodeError:
            comparison_data = {}
        
        # Update all fields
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
        spec.custom_fields = custom_fields if custom_fields else []
        spec.clinical_applications = clinical_applications if clinical_applications else []
        spec.clinical_remarks = request.POST.get("clinical_remarks", "")
        spec.components = components if components else []
        spec.cleaning_instruction = request.POST.get("cleaning_instruction", "")
        spec.product_demo_available = request.POST.get("product_demo_available", "")
        spec.accessories_required = accessories_required if accessories_required else []
        spec.accessories_remarks = request.POST.get("accessories_remarks", "")
        spec.startup_consumables = startup_consumables if startup_consumables else []
        spec.startup_consumables_remarks = request.POST.get("startup_consumables_remarks", "")
        spec.device_dimension = request.POST.get("device_dimension", "")
        spec.device_weight = request.POST.get("device_weight", "")
        spec.comparison_table_data = comparison_data
        spec.is_draft = is_draft
        
        if is_draft:
            spec.draft_saved_at = timezone.now()
        
        spec.save()
        
        # Check if it's a draft or final submission
        if is_draft:
            # Draft save - redirect to view page
            messages.success(request, '✓ Draft saved successfully!')
            return redirect('view_spec', pk=spec.pk)
        else:
            # Final submission - redirect to view page
            spec.is_draft = False
            spec.save()
            messages.success(request, '✓ Specification updated successfully!')
            return redirect("view_spec", pk=spec.pk)

    return render(request, "spec_form_page1.html", {"spec": spec})


def spec_list(request):
    """Display list of all specifications with search and filter capabilities."""
    # Get query parameters
    query = request.GET.get('q', '').strip()
    show_drafts = request.GET.get('drafts', '').lower() == 'true'
    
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
    
    # Order by most recent first
    specs = specs.order_by('-created_at')
    
    context = {
        'specs': specs,
        'query': query,
        'show_drafts': show_drafts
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
        messages.success(request, '✓ Specification deleted successfully!')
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
            row = add_field(f" {component_name}", "", row)
            
            # Component's own specifications
            if component.get('specifications'):
                for spec_item in component['specifications']:
                    spec_name = spec_item.get('name', '')
                    spec_value = spec_item.get('value', '')
                    row = add_field(f"  • {spec_name}", spec_value, row)
            
            # Sub-components
            if component.get('subcomponents'):
                for subcomp in component['subcomponents']:
                    subcomp_name = subcomp.get('name', 'Unnamed Sub-component')
                    row = add_field(f"    {subcomp_name}", "", row)
                    
                    # Sub-component's specifications
                    if subcomp.get('specifications'):
                        for sub_spec in subcomp['specifications']:
                            sub_spec_name = sub_spec.get('name', '')
                            sub_spec_value = sub_spec.get('value', '')
                            row = add_field(f"    • {sub_spec_name}", sub_spec_value, row)
                    
                    # Sub-sub-components
                    if subcomp.get('subsubcomponents'):
                        for subsubcomp in subcomp['subsubcomponents']:
                            subsubcomp_name = subsubcomp.get('name', 'Unnamed Sub-sub-component')
                            row = add_field(f"       {subsubcomp_name}", "", row)
                            
                            # Sub-sub-component's specifications
                            if subsubcomp.get('specifications'):
                                for subsub_spec in subsubcomp['specifications']:
                                    subsub_spec_name = subsub_spec.get('name', '')
                                    subsub_spec_value = subsub_spec.get('value', '')
                                    row = add_field(f"      • {subsub_spec_name}", subsub_spec_value, row)
            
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