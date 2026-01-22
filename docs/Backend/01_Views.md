# Views.py Function Reference

Quick reference for all view functions in `specs/views.py`.

---

## `spec_form_page1(request, spec_id=None)`

**Purpose**: Create a new specification OR display existing one for editing

**URL**: `/` (create) or `/edit/<id>/` (edit with spec_id)

**Methods**: 
- `GET`: Shows empty form (create) or pre-filled form (edit)
- `POST`: Saves data to database

**What it does**:
1. If `spec_id` provided → loads existing spec from database
2. If `POST` request:
   - Checks if it's a draft (`is_draft == 'true'`)
   - Collects all form fields
   - Parses JSON fields (custom_fields, components, comparison_table_data, etc.)
   - Creates new spec OR updates existing one
   - Updates `draft_saved_at` timestamp if draft
   - Saves to database
   - Redirects to view page
3. If `GET` request → shows form

**Key Features**:
- Handles both create and edit in one function
- Uses `safe_int()` helper to prevent crashes on empty numbers
- Validates required fields only for final submissions (not drafts)
- Parses JSON data from JavaScript

**Returns**: 
- POST: Redirect to `view_spec` page
- GET: Renders `spec_form_page1.html` template

---

## `spec_form_page1_edit(request, spec_id)`

**Purpose**: Edit an existing specification (alternative to spec_form_page1)

**URL**: `/edit/<id>/`

**Methods**: 
- `GET`: Shows pre-filled form
- `POST`: Updates database

**What it does**:
1. Loads spec by `spec_id` (404 if not found)
2. If `POST`:
   - Collects all form fields manually (different approach than spec_form_page1)
   - Parses dynamic fields (custom fields, clinical apps, accessories, etc.)
   - Updates all spec fields
   - Sets `is_draft` flag
   - Updates `draft_saved_at` if draft
   - Saves changes
   - Redirects to view page
3. If `GET` → shows form

**Difference from spec_form_page1**:
- Only handles editing (not creation)
- Manually collects list fields using `getlist()`
- More explicit field-by-field updates

**Returns**: 
- POST: Redirect to `view_spec`
- GET: Renders `spec_form_page1.html`

---

## `spec_list(request)`

**Purpose**: Display all specifications with search and filter

**URL**: `/list/`

**Methods**: `GET` only

**What it does**:
1. Gets query parameters:
   - `q`: Search term
   - `drafts`: Show only drafts (true/false)
2. Filters specifications:
   - By draft status if `drafts=true`
   - By search term (searches UMDNS, manufacturer, brand, model)
3. Orders by newest first (`-created_at`)
4. Passes data to template

**Search Fields**:
- UMDNS Number
- UMDNS Term
- Manufacturer Name
- Brand
- Model Name

**Returns**: Renders `spec_list.html` with filtered specs

---

## `view_spec(request, pk)`

**Purpose**: Display a single specification in read-only mode

**URL**: `/view/<id>/`

**Methods**: `GET` only

**What it does**:
1. Loads specification by primary key (`pk`)
2. Returns 404 if not found
3. Passes spec to template

**Simple function**: Just fetches and displays data

**Returns**: Renders `view_spec.html` with spec data

---

## `delete_spec(request, pk)`

**Purpose**: Delete a specification with confirmation

**URL**: `/delete/<id>/`

**Methods**: 
- `GET`: Shows confirmation page
- `POST`: Actually deletes the spec

**What it does**:
1. Loads spec by `pk` (404 if not found)
2. If `POST`:
   - Deletes spec from database
   - Shows success message
   - Redirects to list page
3. If `GET` → shows confirmation page

**Safety**: Requires two steps (GET to confirm, POST to delete)

**Returns**: 
- POST: Redirect to `spec_list`
- GET: Renders `delete_spec.html`

---

## `export_spec_to_excel(request, pk)`

**Purpose**: Export a single specification to Excel format

**URL**: `/export/<id>/`

**Methods**: `GET` only

**What it does**:
1. Loads spec by `pk` (404 if not found)
2. Creates Excel workbook using `openpyxl`
3. Adds formatted sections:
   - General Information (UMDNS, quantity, description)
   - Device Information (manufacturer, model, regulatory)
   - Custom Fields (if any)
   - Clinical Applications (if any)
   - Components & Specifications (with 3-level hierarchy)
   - Accessories Required (if any)
   - Start-Up Consumables (if any)
   - Device Physical Attributes (dimensions, weight, cleaning)
4. Applies styling:
   - Blue section headers with white text
   - Gray subsection headers
   - Bold field labels
   - Auto-sized columns (A=40, B=60)
5. Returns Excel file as download

**Helper Functions Inside**:
- `add_section_header(title, row)` → Creates blue section header
- `add_field(label, value, row)` → Adds label-value pair with formatting

**Component Export Format**:
- Main components: No indent, 📦 emoji
- Subcomponents: 4-space indent, • bullet
- Sub-subcomponents: 8-space indent, • bullet

**File Naming**: `Technical_Spec_{manufacturer}_{model}.xlsx`

**Returns**: Excel file download

---

## Helper Functions

### `safe_int(value, default=None)`

**Purpose**: Convert value to integer without crashing

**Inside**: `spec_form_page1` and `spec_form_page1_edit`

**What it does**:
- Tries to convert value to `int`
- If empty or invalid → returns `default`
- Prevents crashes on empty form fields

**Example**:
```python
safe_int("123", 0)  # Returns 123
safe_int("", 0)     # Returns 0
safe_int(None, 0)   # Returns 0
safe_int("abc", 0)  # Returns 0
```

---

## Data Flow Summary

### Creating New Spec:
```
User fills form → POST to spec_form_page1() → Parse JSON fields → 
Save to database → Redirect to view_spec()
```

### Editing Spec:
```
User clicks Edit → GET spec_form_page1_edit() → Show pre-filled form → 
User edits → POST spec_form_page1_edit() → Update database → 
Redirect to view_spec()
```

### Viewing List:
```
User visits /list/ → spec_list() → Query database → Filter/search → 
Render spec_list.html
```

### Deleting:
```
User clicks Delete → GET delete_spec() → Show confirmation → 
User confirms → POST delete_spec() → Delete from DB → Redirect to list
```

---

## Key Database Operations

| Function | Operation | Model Method |
|----------|-----------|--------------|
| `spec_form_page1` | Create | `Specification(...)` then `.save()` |
| `spec_form_page1` | Update | `spec.field = value` then `.save()` |
| `spec_form_page1_edit` | Update | `spec.field = value` then `.save()` |
| `spec_list` | Read Many | `Specification.objects.all()` |
| `view_spec` | Read One | `get_object_or_404(Specification, pk=pk)` |
| `delete_spec` | Delete | `spec.delete()` |

---

## Important Notes

### Draft System
- `is_draft=True` → Saved as draft
- `is_draft=False` → Final submission
- `draft_saved_at` → Timestamp of last draft save

### JSON Fields
These fields store complex data as JSON:
- `custom_fields`
- `clinical_applications`
- `accessories_required`
- `startup_consumables`
- `components`
- `comparison_table_data`

**Parsed using**: `json.loads(request.POST.get('field_name', '[]'))`

### Messages Framework
Used for user feedback:
- `messages.success()` → Green success message
- `messages.error()` → Red error message

Shows at top of next page after redirect.

---

## Common Issues

**Empty integer fields crash**:
- Fixed with `safe_int()` helper

**JSON parsing errors**:
- Wrapped in `try/except` with error message

**Required field validation**:
- Only enforced for final submissions (not drafts)

**Redirect after save**:
- Draft save → View page (so user can continue editing)
- Final save → View page (to see completed spec)

---

**Last Updated**: January 19, 2026