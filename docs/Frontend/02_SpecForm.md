# spec_form.js Function Reference

Documentation for the main form JavaScript.

---

## Global Variables

### `formChanged`
**Type**: Boolean  
**Initial**: `false`  
**Purpose**: Tracks if user made any changes to the form  
**When true**: Shows warning when leaving page

### `pendingNavigation`
**Type**: String (URL)  
**Initial**: `null`  
**Purpose**: Stores where user wants to go when they click "Back to List"  
**Example**: `'/list/'`

### `isInitialLoad`
**Type**: Boolean  
**Initial**: `true`  
**Purpose**: Prevents form change tracking during initial data loading  
**When false**: Form change tracking is enabled  
**⭐ NEW**: Added to fix false "unsaved changes" warnings when editing specs

### Counters for Dynamic Fields
- `customFieldCounter` - Counts custom device fields
- `clinicalFieldCounter` - Counts clinical application fields
- `accessoriesFieldCounter` - Counts accessories fields
- `startupFieldCounter` - Counts startup consumables fields
- `componentIdCounter` - Counts component IDs

**Why**: Each new field needs a unique ID

---

## Back to List Button

**Element**: `#backToListBtn`  
**Event**: `click`

**What happens**:
```
User clicks "Back to List"
  ↓
Check: Did user make changes? (formChanged === true)
  ↓
YES → Show warning modal
NO  → Go to /list/ immediately
```

**Code logic**:
1. Prevent default link behavior
2. If `formChanged` is true:
   - Set `pendingNavigation = '/list/'`
   - Show Bootstrap modal
3. Else:
   - Navigate to `/list/`

---

## Unsaved Changes Modal

### Button 1: "Leave Without Saving"
**Element**: `#leaveWithoutSaving`  
**What it does**:
1. Set `formChanged = false` (stop warning)
2. Close modal
3. Navigate to `pendingNavigation` URL

**Result**: User leaves, changes lost

---

### Button 2: "Save and Leave"
**Element**: `#saveAndLeave`  
**⭐ UPDATED**: Now serializes ALL dynamic fields before submitting

**What it does**:
1. Close modal
2. Call `serializeAllDynamicFields()` to collect all data
3. Add hidden inputs for:
   - `custom_fields`
   - `clinical_applications`
   - `accessories_required`
   - `startup_consumables`
   - `components_data`
   - `comparison_table_data`
4. Add `is_draft = 'true'`
5. Add `redirect_to = pendingNavigation`
6. Set `formChanged = false`
7. Submit form

**Result**: Saves all data as draft (even if user made no changes), then redirects

**Why the change**: Previously would lose dynamic field data if user clicked "Back to List" without making changes

---

## Toggle Optional Fields

**Fields with toggles**:
- MDA License
- FDA Clearance
- NEA Standards
- MOH Guidelines
- Authorization Letter

**How it works**:
```javascript
User clicks toggle switch
  ↓
Is checked?
  YES → Show field, make required
  NO  → Hide field, remove required, clear value
```

**Example**:
```
Toggle MDA on  → mdaBlock shows, mdaInput required
Toggle MDA off → mdaBlock hides, mdaInput not required, value cleared
```

---

## Custom Device Fields

### `createCustomField(data)`

**⭐ UPDATED**: Now accepts single `data` object parameter

**Purpose**: Add a new custom field to Device Information section

**Parameters**:
- `data` - Object with `{name, value, priority}` (optional, for loading existing data)

**What it creates**:
```html
<div class="custom-field-item" id="custom_field_1">
  <input class="custom-field-name" placeholder="Field Name" value="">
  <input class="custom-field-value" placeholder="Field Value" value="">
  <select class="custom-field-priority">
    <option value="not_specified">Not Specified</option>
    <option value="preferred">Preferred</option>
    <option value="required">Required</option>
  </select>
  <button onclick="removeCustomField('custom_field_1')">Remove</button>
</div>
```

**⭐ NEW Features**:
- Includes priority dropdown (Required/Preferred/Not Specified)
- Applies priority color coding to value field
- Only marks form as changed if NOT during initial load (`!isInitialLoad`)

**Called by**:
- "Add Custom Field" button
- Loading existing data on edit

---

### `removeCustomField(fieldId)`

**Purpose**: Delete a custom field

**Parameters**: `fieldId` - The div ID to remove

**What it does**: 
1. Find element by ID
2. Remove from DOM
3. Set `formChanged = true`

---

## Clinical Applications Fields

### `createClinicalField(data)`

**⭐ UPDATED**: Now accepts single `data` object with priority

**Purpose**: Add a clinical application/procedure field

**Parameters**:
- `data` - Object with `{name, value, priority}` (optional)

**HTML Structure**:
```html
<div class="custom-field-item" id="clinicalField_1">
  <input class="clinical-field-name" placeholder="Application Name">
  <textarea class="clinical-field-value" placeholder="Description"></textarea>
  <select class="clinical-field-priority">
    <option value="not_specified">Not Specified</option>
    <option value="preferred">Preferred</option>
    <option value="required">Required</option>
  </select>
  <button onclick="removeClinicalField('clinicalField_1')">Remove</button>
</div>
```

**⭐ NEW**: Includes priority dropdown and color coding

---

### `removeClinicalField(fieldId)`

**Purpose**: Delete a clinical field  
**Does**: Same as `removeCustomField()` - removes div and sets `formChanged = true`

---

## Accessories Required Fields

### `createAccessoriesField(data)`

**⭐ UPDATED**: Now accepts single `data` object

**Purpose**: Add accessories needed for a clinical application

**Parameters**:
- `data` - Object with `{name, value, priority}` (optional)

**Example**:
- Name: "General Surgery"
- Value: "Scissors, Forceps, Clamps"
- Priority: "Required"

**⭐ NEW**: Includes priority dropdown and color coding

---

### `removeAccessoriesField(fieldId)`

**Purpose**: Delete an accessories field  
**Does**: Removes the div and sets `formChanged = true`

---

## Start-Up Consumables Fields

### `createStartupField(data)`

**⭐ UPDATED**: Now accepts single `data` object

**Purpose**: Add initial consumables needed

**Parameters**:
- `data` - Object with `{name, value, priority}` (optional)

**Example**:
- Name: "Contrast Media"
- Value: "500ml x 10 bottles"
- Priority: "Preferred"

**⭐ NEW**: Includes priority dropdown and color coding

---

### `removeStartupField(fieldId)`

**Purpose**: Delete a startup field  
**Does**: Removes the div and sets `formChanged = true`

---

## Component Hierarchy System

### `generateComponentId()`

**Purpose**: Create unique ID for components

**Returns**: String like `"comp_1705680000000_5"`

**Format**: `comp_${timestamp}_${counter}`

**Why timestamp**: Ensures uniqueness even if counter resets

---

### `addMainComponent()`

**Purpose**: Add a top-level component

**⭐ UPDATED**: Now includes priority dropdowns for name and description

**Creates**:
```html
<div class="component-block" id="comp_123_0">
  <div class="component-header">
    <span>Main Component 1</span>
    <button onclick="removeComponent('comp_123_0')">Remove</button>
  </div>
  
  <input class="component-name priority-field" placeholder="Component name">
  <select class="component-priority">
    <option value="not_specified">Not Specified</option>
    <option value="preferred">Preferred</option>
    <option value="required">Required</option>
  </select>
  
  <textarea class="component-description priority-field" placeholder="Details"></textarea>
  <select class="component-desc-priority">
    <option value="not_specified">Not Specified</option>
    <option value="preferred">Preferred</option>
    <option value="required">Required</option>
  </select>
  
  <div class="subcomponents-container" id="subcomp_comp_123_0"></div>
  
  <button onclick="addSubcomponent('comp_123_0')">+ Add Subcomponent</button>
</div>
```

**⭐ NEW**: Each field (name and description) has its own priority selector

---

### `addSubcomponent(parentId)`

**Purpose**: Add a 2nd-level component under a main component

**Parameters**: `parentId` - ID of parent component

**⭐ UPDATED**: Now includes priority dropdowns for name and description

**Creates**: Similar structure to main component with priority selectors

---

### `addSubSubcomponent(parentId)`

**Purpose**: Add a 3rd-level component (deepest level)

**Parameters**: `parentId` - ID of parent subcomponent

**⭐ UPDATED**: Now includes priority dropdowns for name and description

**Creates**: Simpler structure with priority selectors

---

### `removeComponent(componentId)`

**Purpose**: Delete a component (any level)

**Parameters**: `componentId` - ID of div to remove

**What it does**:
1. Find element by ID
2. Show confirmation: "Remove this and all subcomponents?"
3. If yes → Remove entire div (children removed automatically)

**Important**: Removing a parent removes all children too

---

### `serializeComponents()`

**⭐ UPDATED**: Now includes priority data for each field

**Purpose**: Convert component hierarchy to JSON for database

**Returns**: Array of component objects

**Structure**:
```javascript
[
  {
    name: "Scanner",
    description: "Main imaging unit",
    namePriority: "required",
    descriptionPriority: "preferred",
    subcomponents: [
      {
        name: "Gantry",
        description: "Rotating frame",
        namePriority: "required",
        descriptionPriority: "not_specified",
        subsubcomponents: [
          {
            name: "X-ray Tube",
            description: "Generates X-rays",
            namePriority: "required",
            descriptionPriority: "required"
          }
        ]
      }
    ]
  }
]
```

**⭐ NEW**: Each level now includes `namePriority` and `descriptionPriority`

---

### `loadExistingComponents(componentsData)`

**⭐ UPDATED**: Now restores priority selections and applies color coding

**Purpose**: Rebuild component hierarchy from saved data

**Parameters**: `componentsData` - Array from database

**What it does**:
1. Loop through each component in data
2. Call `addMainComponent()` to create div
3. Fill in name + description
4. **⭐ NEW**: Restore priority selections:
   - Set `namePriority` value
   - Set `descriptionPriority` value
   - Call `applyPriorityColor()` for both fields
5. For each subcomponent in data:
   - Call `addSubcomponent(parentId)`
   - Fill in its data
   - **⭐ NEW**: Restore its priorities
   - For each sub-subcomponent:
     - Call `addSubSubcomponent(subcompId)`
     - Fill in its data
     - **⭐ NEW**: Restore its priorities

**Result**: Recreates exact structure with all priority settings preserved

---

## Priority Color Coding System

**⭐ NEW SECTION**

### `initializePriorityColorCoding()`

**Purpose**: Set up color coding for all priority-enabled fields

**When called**: On `DOMContentLoaded` (page load)

**What it does**:
1. Find all `.priority-selector` dropdowns
2. For each selector:
   - Find corresponding `.priority-field` input/textarea
   - Apply initial color based on current selection
   - Add change event listener

**Example**:
```javascript
// Selector: name="priority_manufacturer_name"
// Target: input with data-field-name="manufacturer_name"
// Result: Input gets colored border based on priority
```

---

### `applyPriorityColor(selector, field)`

**Purpose**: Apply visual color coding to a field based on priority

**Parameters**:
- `selector` - The `<select>` element with priority value
- `field` - The `<input>` or `<textarea>` to color

**What it does**:
1. Get priority value from selector (`required`, `preferred`, `not_specified`)
2. Remove all existing priority classes from field
3. Add new class: `priority-{value}`

**CSS Classes** (defined in `spec_form.css`):
```css
.priority-required {
  border-left: 4px solid #28a745 !important;  /* Green */
  background-color: rgba(40, 167, 69, 0.05);
}

.priority-preferred {
  border-left: 4px solid #fd7e14 !important;  /* Orange */
  background-color: rgba(253, 126, 20, 0.05);
}

.priority-not_specified {
  border-left: 4px solid #6c757d !important;  /* Gray */
  background-color: rgba(108, 117, 125, 0.05);
}
```

**Visual Result**: 
- Required fields → Green left border + light green background
- Preferred fields → Orange left border + light orange background
- Not Specified → Gray left border + light gray background

---

## Form Submission

### Main Form Submit Event

**Element**: `form`  
**Event**: `submit`

**What happens before Django receives form**:

**Step 1**: Set `formChanged = false` (prevent warning)

**Step 2**: Call `serializeAllDynamicFields()` to collect all data

**Step 3**: Add hidden inputs to form with JSON data

**Step 4**: Form submits to Django

**Why hidden inputs**: Django needs JSON data, but HTML forms only send strings

---

### `serializeAllDynamicFields()`

**⭐ NEW FUNCTION**

**Purpose**: Collect ALL dynamic field data in one place

**Returns**: Object with all serialized data

**Structure**:
```javascript
{
  customFields: [{name, value, priority}, ...],
  clinicalFields: [{name, value, priority}, ...],
  accessoriesFields: [{name, value, priority}, ...],
  startupFields: [{name, value, priority}, ...],
  componentsData: [{name, description, namePriority, descriptionPriority, subcomponents}, ...],
  comparisonData: {headers: [...], rows: [[...], ...]}
}
```

**⭐ NEW**: Includes priority data for all fields

**What it does**:
1. Query all custom field items, map to objects with priority
2. Query all clinical field items, map to objects with priority
3. Query all accessories field items, map to objects with priority
4. Query all startup field items, map to objects with priority
5. Call `serializeComponents()` for component hierarchy
6. Call `window.serializeComparisonTable()` if available
7. Return all data as single object

**⭐ NEW**: Filters out empty custom fields (where `name` is blank)

**Used by**:
- Form submit event
- "Save and Leave" button
- "Save as Draft" button

---

### `addHiddenInput(name, value)` Helper

**⭐ UPDATED**: Now removes existing input before adding new one

**Purpose**: Add or update hidden input with JSON data

**Parameters**:
- `name` - Input name attribute
- `value` - JavaScript object/array or string

**What it does**:
1. **⭐ NEW**: Remove existing input with same name (prevents duplicates)
2. Create new `<input type="hidden">`
3. Set name attribute
4. Set value to `JSON.stringify(value)` if object, otherwise use as-is
5. Append to form
6. Log to console

**Why remove first**: Prevents duplicate hidden inputs when called multiple times

---

## Save as Draft Button

**Element**: `#saveDraftBtn`  
**Event**: `click`

**⭐ UPDATED**: Now properly serializes all dynamic fields

**What it does**:

**Step 1**: Prevent default (stops form from submitting immediately)

**Step 2**: Set `formChanged = false`

**Step 3**: Call `serializeAllDynamicFields()` to get all data

**Step 4**: Add hidden inputs for all dynamic fields:
```javascript
addHiddenInput('custom_fields', data.customFields);
addHiddenInput('clinical_applications', data.clinicalFields);
addHiddenInput('accessories_required', data.accessoriesFields);
addHiddenInput('startup_consumables', data.startupFields);
addHiddenInput('components_data', data.componentsData);
addHiddenInput('comparison_table_data', data.comparisonData);
```

**Step 5**: Add draft flag:
```javascript
addHiddenInput('is_draft', 'true');
```

**Step 6**: Submit form with `.submit()` after 100ms delay

**Result**: Django receives all data with `is_draft=true`, saves as draft

**Why 100ms delay**: Ensures hidden inputs are fully added before submission

---

## Initial Load Protection

**⭐ NEW SECTION**

### Problem
When editing a spec, loading existing fields triggers `formChanged = true`, causing false "unsaved changes" warnings.

### Solution
Use `isInitialLoad` flag to prevent change tracking during data loading.

**How it works**:

**Step 1**: Set `isInitialLoad = true` at top of file

**Step 2**: In all `create*Field()` functions, check before marking changed:
```javascript
if (!isInitialLoad) {
  formChanged = true;
}
```

**Step 3**: At end of file (after all auto-loading completes), reset flag:
```javascript
setTimeout(() => {
  isInitialLoad = false;
  formChanged = false;
  console.log('✅ Initial load complete, form change tracking enabled');
}, 500);
```

**Result**: 
- Loading existing data → No "unsaved changes" warning
- User makes actual edits → Warning appears correctly

---

## Track Form Changes

### Input Event Listener

**Element**: `form`  
**Event**: `input`

**What it does**: `formChanged = true`

**When it fires**: Any typing, checkbox change, dropdown selection

**Result**: Enables "unsaved changes" warning

**Note**: Only tracks static form fields. Dynamic fields set `formChanged` in their create/remove functions.

---

### Before Unload Event

**Element**: `window`  
**Event**: `beforeunload`

**What it does**:
```javascript
if (formChanged) {
  e.preventDefault();  // Browser shows generic warning
  e.returnValue = '';  // Required for Chrome
}
```

**When it fires**:
- User closes tab/window
- User navigates away
- User refreshes page

**Result**: Browser shows: "Leave site? Changes you made may not be saved"

---

## 🌍 Global Function Exports

These functions are made global so HTML `onclick` attributes can call them:

```javascript
window.removeCustomField = removeCustomField;
window.removeClinicalField = removeClinicalField;
window.removeAccessoriesField = removeAccessoriesField;
window.removeStartupField = removeStartupField;
window.removeComponent = removeComponent;
window.addSubcomponent = addSubcomponent;
window.addSubSubcomponent = addSubSubcomponent;
window.loadExistingComponents = loadExistingComponents;
```

**Why needed**: HTML `onclick="removeCustomField('id')"` looks in global scope

---

## Complete Data Flow Example

**User creates a spec with everything:**

1. Fills basic fields (UMDNS, manufacturer, etc.)
2. Sets manufacturer priority to "Required"
3. Adds 2 custom fields with priorities
4. Adds 1 clinical application with priority
5. Adds main component with 2 subcomponents (all with priorities)
6. Fills comparison table with 3 models
7. Clicks "Save as Draft"

**What JavaScript does:**

```javascript
// Collect custom fields with priorities
customFields = [
  {name: "Warranty", value: "5 years", priority: "required"},
  {name: "Service", value: "Monthly", priority: "preferred"}
]

// Collect clinical fields with priorities
clinicalFields = [
  {name: "Cardiac Imaging", value: "Heart scans", priority: "required"}
]

// Serialize components with priorities
componentsData = [
  {
    name: "Scanner",
    description: "Main unit",
    namePriority: "required",
    descriptionPriority: "preferred",
    subcomponents: [
      {
        name: "Gantry", 
        description: "...", 
        namePriority: "required",
        descriptionPriority: "not_specified",
        subsubcomponents: []
      },
      {
        name: "Table", 
        description: "...", 
        namePriority: "preferred",
        descriptionPriority: "preferred",
        subsubcomponents: []
      }
    ]
  }
]

// Get comparison data
comparisonData = {
  headers: ["Spec", "Siemens", "GE", "Philips"],
  rows: [
    ["Weight", "250kg", "300kg", "280kg"],
    ["Power", "220V", "220V", "240V"]
  ]
}

// Add to form as JSON strings
<input name="custom_fields" value='[{"name":"Warranty","priority":"required",...}]'>
<input name="clinical_applications" value='[{"name":"Cardiac","priority":"required",...}]'>
<input name="components_data" value='[{"name":"Scanner","namePriority":"required",...}]'>
<input name="comparison_table_data" value='{"headers":[...],...}'>
<input name="is_draft" value="true">

// Submit to Django
```

**Django receives all this data including priorities and saves to database!**

---

## Key Concepts

### Why JSON.stringify()?
- JavaScript objects can't be sent in forms
- Must convert to string first
- Django will parse back to Python dict/list

### Why unique IDs?
- Each dynamic field needs unique ID to remove it
- Using timestamp + counter prevents duplicates

### Why :scope selector?
```javascript
compBlock.querySelectorAll(':scope > .subcomponents-container > .subcomponent-block')
```
- `:scope >` means "direct children only"
- Without it, would get ALL subcomponents (including nested ones)

### Why window.functionName?
- `onclick` attributes in HTML look in global scope
- Functions defined in script are not global by default
- Must explicitly export: `window.myFunction = myFunction`

### **⭐ NEW**: Why isInitialLoad flag?
- Loading existing data triggers input events
- Without flag, editing a spec immediately shows "unsaved changes" warning
- Flag prevents change tracking until after all data is loaded
- After 500ms (when all auto-loading is done), flag is set to false

### **⭐ NEW**: Why filter empty custom fields?
```javascript
.filter(field => field.name && field.name.trim() !== '')
```
- Prevents saving empty placeholder fields
- User might add field then decide not to use it
- Without filter, empty fields would clutter database

### **⭐ NEW**: Why priority color coding?
- Visual feedback shows field importance at a glance
- Green border = Required (must match exactly)
- Orange border = Preferred (vendor should aim for this)
- Gray border = Not Specified (informational only)
- Helps users understand spec priorities when viewing

---

## Troubleshooting

### Issue: "Unsaved changes" warning appears when just viewing
**Cause**: `isInitialLoad` not working  
**Fix**: Check timeout at end of file is present and fires after all loading completes

### Issue: Dynamic field priorities not saving
**Cause**: `serializeAllDynamicFields()` not collecting priority values  
**Fix**: Ensure all field serialization includes `priority: selector.value`

### Issue: Component priorities reset to "Not Specified" when editing
**Cause**: `loadExistingComponents()` not restoring priority values  
**Fix**: Check that code sets `namePriority` and `descriptionPriority` values and calls `applyPriorityColor()`

### Issue: Empty custom fields keep appearing
**Cause**: No filter on empty fields when loading  
**Fix**: Add `.filter(field => field.name && field.name.trim() !== '')` to loading code

### Issue: Duplicate hidden inputs in form
**Cause**: `addHiddenInput()` not removing old input first  
**Fix**: Check that function calls `.remove()` on existing input before creating new one

---

**Last Updated**: January 22, 2026 