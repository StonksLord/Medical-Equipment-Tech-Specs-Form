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
**What it does**:
1. Close modal
2. Set `formChanged = false`
3. Add hidden input: `is_draft = 'true'`
4. Add hidden input: `redirect_to = pendingNavigation`
5. Submit form

**Result**: Saves as draft, then redirects to where user wanted to go

---

## Toggle Optional Fields

**Fields with toggles**:
- MDA License
- FDA Clearance
- NEA Standards
- MOH Guidelines
- Authorization Letter
- (More to add)...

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

### `createCustomField(name, value)`

**Purpose**: Add a new custom field to Device Information section

**Parameters**:
- `name` - Field label (e.g., "Warranty Period")
- `value` - Field content (e.g., "5 years")

**What it creates**:
```html
<div class="custom-field-item" id="customField_1">
  <button onclick="removeCustomField('customField_1')">Remove</button>
  <input placeholder="Field Name" value="Warranty Period">
  <textarea placeholder="Field Value">5 years</textarea>
</div>
```

**Called by**:
- "Add Custom Field" button
- Loading existing data on edit

---

### `removeCustomField(fieldId)`

**Purpose**: Delete a custom field

**Parameters**: `fieldId` - The div ID to remove

**What it does**: `document.getElementById(fieldId).remove()`

**Simple!**

---

## Clinical Applications Fields

### `createClinicalField(name, value)`

**Purpose**: Add a clinical application/procedure field

**Similar to custom fields**, but for:
- Application name (e.g., "Cardiac Imaging")
- Description (e.g., "Used for heart scans")

**HTML Structure**:
```html
<div class="field-group-item" id="clinicalField_1">
  <button onclick="removeClinicalField('clinicalField_1')">Remove</button>
  <input placeholder="Application Name">
  <textarea placeholder="Description"></textarea>
</div>
```

---

### `removeClinicalField(fieldId)`

**Purpose**: Delete a clinical field  
**Does**: Same as `removeCustomField()` - just removes the div

---

## 🔧 Accessories Required Fields

### `createAccessoriesField(name, value)`

**Purpose**: Add accessories needed for a clinical application

**Example**:
- Name: "General Surgery"
- Value: "Scissors, Forceps, Clamps"

**Same pattern** as custom/clinical fields:
- Create div with unique ID
- Add input + textarea
- Add remove button

---

### `removeAccessoriesField(fieldId)`

**Purpose**: Delete an accessories field  
**Does**: Removes the div

---

## Start-Up Consumables Fields

### `createStartupField(name, value)`

**Purpose**: Add initial consumables needed

**Example**:
- Name: "Contrast Media"
- Value: "500ml x 10 bottles"

**Same pattern** as other dynamic fields

---

### `removeStartupField(fieldId)`

**Purpose**: Delete a startup field  
**Does**: Removes the div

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

**Creates**:
```html
<div class="component-block" id="comp_123_0">
  <h5>Main Component 1</h5>
  <button onclick="removeComponent('comp_123_0')">Remove</button>
  
  <input class="component-name" placeholder="Component name">
  <textarea class="component-description" placeholder="Details"></textarea>
  
  <div class="subcomponents-container" id="subcomp_comp_123_0"></div>
  
  <button onclick="addSubcomponent('comp_123_0')">+ Add Subcomponent</button>
</div>
```

**Key parts**:
- Input for name
- Textarea for description
- Container for subcomponents
- Button to add subcomponents

---

### `addSubcomponent(parentId)`

**Purpose**: Add a 2nd-level component under a main component

**Parameters**: `parentId` - ID of parent component

**Creates**: Similar structure to main component, but:
- Goes inside `#subcomp_{parentId}` container
- Has button to add sub-subcomponents
- Styled differently (indented)

**Example flow**:
```
Main Component "Scanner"
  └─ Subcomponent "Screen" (added by addSubcomponent('scanner_id'))
       └─ Container for sub-subcomponents
```

---

### `addSubSubcomponent(parentId)`

**Purpose**: Add a 3rd-level component (deepest level)

**Parameters**: `parentId` - ID of parent subcomponent

**Creates**: Simpler structure:
- Just name + description
- No "add more" button (3 levels max)
- Goes inside `#subsubcomp_{parentId}` container

**Example**:
```
Main Component "Scanner"
  └─ Subcomponent "Gantry"
       └─ Sub-subcomponent "X-ray Tube" (added by addSubSubcomponent('gantry_id'))
```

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

**Purpose**: Convert component hierarchy to JSON for database

**Returns**: Array of component objects

**Structure**:
```javascript
[
  {
    name: "Scanner",
    description: "Main imaging unit",
    subcomponents: [
      {
        name: "Gantry",
        description: "Rotating frame",
        subsubcomponents: [
          {
            name: "X-ray Tube",
            description: "Generates X-rays"
          }
        ]
      }
    ]
  }
]
```

**How it works**:
1. Loop through all `.component-block` divs
2. For each, get name + description
3. Loop through subcomponents in that component
4. For each subcomponent, loop through sub-subcomponents
5. Build nested structure

**Tricky part**: Uses `:scope >` selector to only get direct children

---

### `loadExistingComponents(componentsData)`

**Purpose**: Rebuild component hierarchy from saved data

**Parameters**: `componentsData` - Array from database

**What it does**:
1. Loop through each component in data
2. Call `addMainComponent()` to create div
3. Fill in name + description
4. For each subcomponent in data:
   - Call `addSubcomponent(parentId)`
   - Fill in its data
   - For each sub-subcomponent:
     - Call `addSubSubcomponent(subcompId)`
     - Fill in its data

**Result**: Recreates exact structure user had before

**Made global**: `window.loadExistingComponents` so template can call it

---

## Form Submission

### Main Form Submit Event

**Element**: `form`  
**Event**: `submit`

**What happens before Django receives form**:

**Step 1**: Set `formChanged = false` (prevent warning)

**Step 2**: Collect all dynamic fields into arrays:
```javascript
customFields = [{name: "Warranty", value: "5 years"}, ...]
clinicalFields = [{name: "Cardiac", value: "Heart scans"}, ...]
accessoriesFields = [...]
startupFields = [...]
```

**Step 3**: Serialize component hierarchy:
```javascript
componentsData = serializeComponents()
```

**Step 4**: Get comparison table data:
```javascript
comparisonData = window.serializeComparisonTable()
```

**Step 5**: Add hidden inputs to form:
```html
<input type="hidden" name="custom_fields" value='[{...}]'>
<input type="hidden" name="clinical_applications" value='[{...}]'>
<input type="hidden" name="accessories_required" value='[{...}]'>
<input type="hidden" name="startup_consumables" value='[{...}]'>
<input type="hidden" name="components_data" value='[{...}]'>
<input type="hidden" name="comparison_table_data" value='{"headers":[...],"rows":[...]}'>
```

**Step 6**: Form submits to Django

**Why hidden inputs**: Django needs JSON data, but HTML forms only send strings

---

### `addHiddenInput(name, value)` Helper

**Purpose**: Add or update hidden input with JSON data

**Parameters**:
- `name` - Input name attribute
- `value` - JavaScript object/array

**What it does**:
1. Look for existing input with that name
2. If not found, create new `<input type="hidden">`
3. Set value to `JSON.stringify(value)`
4. Append to form

**Why check if exists**: Avoids duplicate inputs

---

## Save as Draft Button

**Element**: `#saveDraftBtn`  
**Event**: `click`

**What it does differently from regular submit**:

**Step 1**: Prevent default (stops form from submitting immediately)

**Step 2**: Set `formChanged = false`

**Step 3**: Remove old draft input if exists (avoid duplicates)

**Step 4**: Add new hidden input:
```html
<input type="hidden" name="is_draft" value="true">
```

**Step 5**: Get comparison table data:
```javascript
comparisonData = window.serializeComparisonTable()
```

**Step 6**: If comparison data exists, add it:
```javascript
<input type="hidden" name="comparison_table_data" value='...'>
```

**Step 7**: Submit form with `.submit()`

**Result**: Django receives `is_draft=true`, saves as draft, redirects to view page

---

## Track Form Changes

### Input Event Listener

**Element**: `form`  
**Event**: `input`

**What it does**: `formChanged = true`

**When it fires**: Any typing, checkbox change, dropdown selection

**Result**: Enables "unsaved changes" warning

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
2. Adds 2 custom fields
3. Adds 1 clinical application
4. Adds main component with 2 subcomponents
5. Fills comparison table with 3 models
6. Clicks "Save as Draft"

**What JavaScript does:**

```javascript
// Collect custom fields
customFields = [
  {name: "Warranty", value: "5 years"},
  {name: "Service", value: "Monthly"}
]

// Collect clinical fields
clinicalFields = [
  {name: "Cardiac Imaging", value: "Heart scans"}
]

// Serialize components
componentsData = [
  {
    name: "Scanner",
    description: "Main unit",
    subcomponents: [
      {name: "Gantry", description: "...", subsubcomponents: []},
      {name: "Table", description: "...", subsubcomponents: []}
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
<input name="custom_fields" value='[{"name":"Warranty",...}]'>
<input name="clinical_applications" value='[{"name":"Cardiac",...}]'>
<input name="components_data" value='[{"name":"Scanner",...}]'>
<input name="comparison_table_data" value='{"headers":[...],...}'>
<input name="is_draft" value="true">

// Submit to Django
```

**Django receives all this data and saves to database!**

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

---

**Last Updated**: January 19, 2026