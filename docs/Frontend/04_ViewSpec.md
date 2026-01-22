# view_spec.js & view_spec.html - View Page Reference

Documentation for the read-only specification view page.

**Last Updated**: January 22, 2026

---

## 🎯 What This Page Does

- Displays complete specification details in read-only format
- Shows priority color coding for all fields
- Opens/closes comparison table panel
- Displays comparison data (read-only)
- Allows panel resizing by dragging
- Saves panel width preference

---

## 🎨 Priority Display System

**⭐ NEW SECTION**

### Priority Badges

Every field with a priority setting shows a colored badge next to its label.

**Badge Styles** (in `view_spec.css`):

```css
.priority-badge.required {
  background-color: #d4edda;    /* Light green */
  color: #155724;               /* Dark green text */
  border: 1px solid #c3e6cb;    /* Green border */
}

.priority-badge.preferred {
  background-color: #fff3cd;    /* Light yellow */
  color: #856404;               /* Dark yellow text */
  border: 1px solid #ffeaa7;    /* Yellow border */
}

.priority-badge.not_specified {
  background-color: #e2e3e5;    /* Light gray */
  color: #6c757d;               /* Dark gray text */
  border: 1px solid #d6d8db;    /* Gray border */
}
```

**HTML Structure**:
```html
<div class="detail-label">
  Manufacturer Name:
  <span class="priority-badge required">
    REQUIRED
  </span>
</div>
```

**Display Text** (via `priority_display` filter):
- `required` → "REQUIRED"
- `preferred` → "PREFERRED"
- `not_specified` → "NOT SPECIFIED"

---

### Priority Value Highlighting

Fields with priorities also get colored left borders and subtle backgrounds.

**CSS Classes**:

```css
.detail-value.priority-required {
  background-color: rgba(40, 167, 69, 0.05);   /* Very light green */
  border-left: 3px solid #28a745;              /* Green left border */
  padding-left: 12px;
}

.detail-value.priority-preferred {
  background-color: rgba(253, 126, 20, 0.05);  /* Very light orange */
  border-left: 3px solid #fd7e14;              /* Orange left border */
  padding-left: 12px;
}

.detail-value.priority-not_specified {
  background-color: rgba(108, 117, 125, 0.05); /* Very light gray */
  border-left: 3px solid #6c757d;              /* Gray left border */
  padding-left: 12px;
}
```

**Visual Result**:
- Required fields → Green badge + green left border
- Preferred fields → Yellow badge + orange left border
- Not Specified → Gray badge + gray left border

---

### Template Filter: `priority_display`

**⭐ NEW FILTER** (in `specs/templatetags/spec_filters.py`)

**Purpose**: Convert database priority values to human-readable text

**Usage in template**:
```django
{{ spec.field_priorities.manufacturer_name|priority_display }}
```

**Conversion**:
- Input: `"required"` → Output: `"REQUIRED"`
- Input: `"preferred"` → Output: `"PREFERRED"`
- Input: `"not_specified"` → Output: `"NOT SPECIFIED"`
- Input: `""` or `None` → Output: `""`

**Why needed**: Database stores lowercase with underscores, display needs uppercase with spaces

---

## 📋 Field Priority Display

**⭐ UPDATED SECTION**

### Static Fields with Priorities

All standard device fields can have priorities:

**Example - Manufacturer Name**:
```html
<div class="detail-row">
  <div class="detail-label">
    Manufacturer Name:
    {% if spec.field_priorities.manufacturer_name %}
      <span class="priority-badge {{ spec.field_priorities.manufacturer_name }}">
        {{ spec.field_priorities.manufacturer_name|priority_display }}
      </span>
    {% endif %}
  </div>
  <div class="detail-value {% if spec.field_priorities.manufacturer_name %}priority-{{ spec.field_priorities.manufacturer_name }}{% endif %}">
    {{ spec.manufacturer_name }}
  </div>
</div>
```

**Fields with priority support**:
- Manufacturer Name
- Brand
- Model Name
- Year First Production
- Expected EOL
- Brochure
- Instruction for Use
- Model Picture
- Device Remarks
- MDA License Number
- FDA Clearance
- NEA Standards
- MOH Guidelines
- Authorization Letter
- Cleaning Instruction
- Product Demo Available
- Device Dimension
- Device Weight

---

### Custom Fields with Priorities

**Example**:
```html
{% for field in spec.custom_fields %}
<div class="detail-row">
  <div class="detail-label">
    {{ field.name }}:
    {% if field.priority %}
      <span class="priority-badge {{ field.priority }}">
        {{ field.priority|priority_display }}
      </span>
    {% endif %}
  </div>
  <div class="detail-value {% if field.priority %}priority-{{ field.priority }}{% endif %}">
    {{ field.value|default:"—" }}
  </div>
</div>
{% endfor %}
```

**Data structure from database**:
```python
custom_fields = [
  {
    "name": "Warranty Period",
    "value": "5 years",
    "priority": "required"
  },
  {
    "name": "Service Contract",
    "value": "Annual maintenance",
    "priority": "preferred"
  }
]
```

---

### Clinical Applications with Priorities

**Example**:
```html
{% for app in spec.clinical_applications %}
<div class="detail-row">
  <div class="detail-label">
    {{ app.name }}:
    {% if app.priority %}
      <span class="priority-badge {{ app.priority }}">
        {{ app.priority|priority_display }}
      </span>
    {% endif %}
  </div>
  <div class="detail-value {% if app.priority %}priority-{{ app.priority }}{% endif %}">
    {{ app.value }}
  </div>
</div>
{% endfor %}
```

---

### Accessories with Priorities

**Example**:
```html
{% for accessory in spec.accessories_required %}
<div class="detail-row">
  <div class="detail-label">
    {{ accessory.name }}:
    {% if accessory.priority %}
      <span class="priority-badge {{ accessory.priority }}">
        {{ accessory.priority|priority_display }}
      </span>
    {% endif %}
  </div>
  <div class="detail-value {% if accessory.priority %}priority-{{ accessory.priority }}{% endif %}">
    {{ accessory.value }}
  </div>
</div>
{% endfor %}
```

---

### Start-Up Consumables with Priorities

**Example**:
```html
{% for consumable in spec.startup_consumables %}
<div class="detail-row">
  <div class="detail-label">
    {{ consumable.name }}:
    {% if consumable.priority %}
      <span class="priority-badge {{ consumable.priority }}">
        {{ consumable.priority|priority_display }}
      </span>
    {% endif %}
  </div>
  <div class="detail-value {% if consumable.priority %}priority-{{ consumable.priority }}{% endif %}">
    {{ consumable.value }}
  </div>
</div>
{% endfor %}
```

---

### Components with Priorities

**⭐ MAJOR UPDATE**: Components now show priorities for BOTH name and description at all 3 levels.

**Example - Main Component**:
```html
<div class="component-item">
  <!-- Component Name with Priority -->
  <div class="detail-row">
    <div class="detail-label">
      Component Name:
      {% if component.namePriority %}
        <span class="priority-badge {{ component.namePriority }}">
          {{ component.namePriority|priority_display }}
        </span>
      {% endif %}
    </div>
    <div class="detail-value {% if component.namePriority %}priority-{{ component.namePriority }}{% endif %}">
      <strong>{{ component.name }}</strong>
    </div>
  </div>
  
  <!-- Component Description with Priority -->
  <div class="detail-row">
    <div class="detail-label">
      Description:
      {% if component.descriptionPriority %}
        <span class="priority-badge {{ component.descriptionPriority }}">
          {{ component.descriptionPriority|priority_display }}
        </span>
      {% endif %}
    </div>
    <div class="detail-value {% if component.descriptionPriority %}priority-{{ component.descriptionPriority }}{% endif %}">
      {{ component.description }}
    </div>
  </div>
</div>
```

**Data structure from database**:
```python
components = [
  {
    "name": "Scanner Gantry",
    "description": "Main rotating frame",
    "namePriority": "required",
    "descriptionPriority": "preferred",
    "subcomponents": [
      {
        "name": "X-ray Tube",
        "description": "Generates X-rays",
        "namePriority": "required",
        "descriptionPriority": "required",
        "subsubcomponents": [
          {
            "name": "Cathode Assembly",
            "description": "Electron source",
            "namePriority": "preferred",
            "descriptionPriority": "not_specified"
          }
        ]
      }
    ]
  }
]
```

**All 3 levels show priorities**:
1. **Main Component** - Both name and description
2. **Subcomponent** - Both name and description
3. **Sub-subcomponent** - Both name and description

---

## 🎨 Component Hierarchy Styling

**Component nesting is shown with background colors** (unchanged):

```css
.component-item {
  background-color: #f8f9fa;   /* Lightest gray */
  border: 1px solid #dee2e6;
  padding: 15px;
}

.subcomponent-item {
  background-color: #e9ecef;   /* Medium gray */
  border: 1px solid #ced4da;
  margin-left: 20px;           /* Indented */
}

.sub-subcomponent-item {
  background-color: #dee2e6;   /* Darker gray */
  border: 1px solid #adb5bd;
  margin-left: 20px;           /* Further indented */
}
```

**Visual hierarchy**:
```
┌─ Component 1 (lightest, flush left)
│  ├─ Subcomponent 1.1 (medium, indented 20px)
│  │  └─ Sub-sub 1.1.1 (darkest, indented 40px)
│  └─ Subcomponent 1.2 (medium, indented 20px)
```

---

## 📊 Complete Visual Example

**How a field with priority looks**:

```
┌──────────────────────────────────────────────────┐
│ Manufacturer Name:  [REQUIRED]  ← Badge          │
│ ┃ Siemens                       ← Green border   │
│ ┃                               ← Light bg       │
└──────────────────────────────────────────────────┘
```

**CSS breakdown**:
1. Badge: Green background with dark green text
2. Border: 3px solid green on left side
3. Background: Very subtle green tint (5% opacity)
4. Padding: Extra 12px on left for spacing

---

## 📦 The Elements (unchanged)

### `comparisonPanel`
**Element**: `#comparisonPanel`  
**What it is**: The sliding panel on the right side

### `comparisonToggle`
**Element**: `#comparisonToggle`  
**What it is**: The vertical "📊 COMPARISON TABLE" button

### `closeComparison`
**Element**: `#closeComparison`  
**What it is**: The X button to close panel

### `compTableHeader`
**Element**: `#compTableHeader`  
**What it is**: The `<thead>` - table column headers

### `compTableBody`
**Element**: `#compTableBody`  
**What it is**: The `<tbody>` - table rows with data

### `resizeHandle`
**Element**: `#resizeHandle`  
**What it is**: The draggable left edge of panel

---

## 🔘 Opening the Panel (unchanged)

**When user clicks toggle button**:

```javascript
Is panel open?

YES (panel has 'open' class):
  → Close it
  → Slide panel off screen (right: -450px)
  → Move button back to edge (right: 0px)

NO (panel closed):
  → Open it
  → Slide panel on screen (right: 0px)
  → Move button with panel (right: 450px)
```

**Result**: Panel slides in/out smoothly

---

## ❌ Closing the Panel (unchanged)

**When user clicks X button**:

```javascript
Get current panel width
Close panel (remove 'open' class)
Slide off screen: right = -(width)px
Move button to edge: right = 0px
```

**Result**: Panel slides out, button returns to edge

---

## 📂 Loading Comparison Data (unchanged)

### `loadComparisonData()`

**When it runs**: Page loads

**What it does**:

**Step 1 - Check if data exists**
```javascript
Look for data in localStorage: 'comparisonTableData'

If NOT found:
  Show "No comparison data" message
  Stop
```

**Step 2 - Parse the data**
```javascript
Get saved data (JSON string)
Convert to object:
  {
    headers: ["Specification", "Model A", "Model B"],
    rows: [
      ["Weight", "250kg", "300kg"],
      ["Power", "220V", "240V"]
    ]
  }
```

**Step 3 - Clear existing table**
```javascript
Delete all header cells
Delete all body rows
Hide empty state message
```

**Step 4 - Build header**
```javascript
For each header text:
  Create <th>
  Add read-only div with text
  Add to header row

Example:
  <th><div class="view-cell">Specification</div></th>
  <th><div class="view-cell">Model A</div></th>
```

**Step 5 - Build rows**
```javascript
For each row in data:
  Create <tr>
  For each cell value:
    Create <td>
    Add read-only div with text (or "-" if empty)
    Add to row
  Add row to table body

Example:
  <tr>
    <td><div class="view-cell">Weight</div></td>
    <td><div class="view-cell">250kg</div></td>
  </tr>
```

**Result**: Table shows saved comparison data

---

## 🛡️ Security: `escapeHtml(text)` (unchanged)

**Purpose**: Prevent malicious code in table data

**What it does**:
```javascript
Input: "<script>alert('bad')</script>"

Create empty div
Set text content (converts < to &lt; etc.)
Get HTML: "&lt;script&gt;alert('bad')&lt;/script&gt;"

Output: Shows as plain text, doesn't run code
```

**Why needed**: User-entered data might contain HTML/JavaScript

---

## 📏 Resizing the Panel (unchanged)

### Step 1: Mouse Down (Start Dragging)

**When user clicks resize handle**:
```javascript
Set isResizing = true
Remember starting X position
Change cursor to ⟷ (resize cursor)
Disable text selection (prevents highlighting)
Turn off CSS transition (smoother dragging)
```

---

### Step 2: Mouse Move (While Dragging)

**When user moves mouse (and isResizing = true)**:
```javascript
Calculate how far mouse moved:
  deltaX = startX - currentX

Calculate new panel width:
  newWidth = currentWidth + deltaX

Check limits:
  Too small? (< 350px) → Don't resize
  Too big? (> 80% screen) → Don't resize
  
If within limits:
  Set panel width = newWidth
  Update button position
  Update panel position
  Save new width to localStorage
```

**Example**:
```
Panel width: 450px
User drags left 50px
New width: 450 + 50 = 500px
Update panel: width = 500px ✓
```

---

### Step 3: Mouse Up (Stop Dragging)

**When user releases mouse**:
```javascript
Set isResizing = false
Restore normal cursor
Re-enable text selection
Turn CSS transition back on (after 50ms delay)
```

**Why delay**: Prevents transition from animating when drag ends

---

## 💾 Saving Panel Width (unchanged)

**Where saved**: `localStorage.getItem('comparisonPanelWidth')`

**When saved**: Every time user resizes panel

**Example**:
```javascript
User resizes to 600px
→ localStorage saves: 'comparisonPanelWidth' = '600'

User refreshes page
→ Panel loads with width: 600px
```

---

## 🔄 Loading Saved Width (unchanged)

**When page loads**:

```javascript
Get saved width from localStorage

If saved width exists:
  Check if within limits (350px - 80% screen)
  
  If valid:
    Set panel width = saved width
    Set panel position off-screen (closed by default)
  
  If invalid:
    Use default width (450px)
```

---

## 🎨 Complete Data Flow Example

**⭐ UPDATED** - Now includes priority data

### User views a spec with all features

**Spec data includes**:
```python
{
  "manufacturer_name": "Siemens",
  "brand": "Healthineers",
  "model_name": "SOMATOM Drive",
  "field_priorities": {
    "manufacturer_name": "required",
    "brand": "preferred",
    "model_name": "required"
  },
  "custom_fields": [
    {
      "name": "Warranty",
      "value": "5 years",
      "priority": "required"
    }
  ],
  "components": [
    {
      "name": "Scanner",
      "description": "Main imaging unit",
      "namePriority": "required",
      "descriptionPriority": "preferred",
      "subcomponents": []
    }
  ]
}
```

**What user sees**:

```
┌─ Device Information ────────────────────────────┐
│                                                  │
│ Manufacturer Name:  [REQUIRED] ← Green badge    │
│ ┃ Siemens                      ← Green border   │
│                                                  │
│ Brand:  [PREFERRED]            ← Yellow badge   │
│ ┃ Healthineers                 ← Orange border  │
│                                                  │
│ Model Name:  [REQUIRED]        ← Green badge    │
│ ┃ SOMATOM Drive                ← Green border   │
│                                                  │
└──────────────────────────────────────────────────┘

┌─ Additional Custom Fields ──────────────────────┐
│                                                  │
│ Warranty:  [REQUIRED]          ← Green badge    │
│ ┃ 5 years                      ← Green border   │
│                                                  │
└──────────────────────────────────────────────────┘

┌─ Components & Specifications ───────────────────┐
│                                                  │
│ ┌─ Component ────────────────────────────────┐  │
│ │ Component Name:  [REQUIRED]                │  │
│ │ ┃ Scanner                                  │  │
│ │                                            │  │
│ │ Description:  [PREFERRED]                  │  │
│ │ ┃ Main imaging unit                        │  │
│ └────────────────────────────────────────────┘  │
│                                                  │
└──────────────────────────────────────────────────┘
```

---

## 🔍 Template Logic Breakdown

### Conditional Priority Display

**Pattern used throughout**:
```django
{% if spec.field_priorities.FIELDNAME %}
  <span class="priority-badge {{ spec.field_priorities.FIELDNAME }}">
    {{ spec.field_priorities.FIELDNAME|priority_display }}
  </span>
{% endif %}
```

**Why `{% if %}` check**: 
- Some specs might not have priorities set
- Prevents showing empty badges
- Backwards compatible with old data

**Class binding**:
```django
<div class="detail-value {% if PRIORITY %}priority-{{ PRIORITY }}{% endif %}">
```

**Result**:
- If `priority = "required"` → `class="detail-value priority-required"`
- If no priority → `class="detail-value"`

---

## 💡 Key Concepts

### Django Template Filter

**What is it**: A function that transforms data in templates

**Our filter**:
```python
@register.filter
def priority_display(value):
    if value == 'not_specified':
        return 'NOT SPECIFIED'
    elif value == 'preferred':
        return 'PREFERRED'
    elif value == 'required':
        return 'REQUIRED'
    return value.upper() if value else ''
```

**How to use**:
```django
{{ variable|filter_name }}
{{ "required"|priority_display }}  → "REQUIRED"
```

### CSS Specificity for Priorities

**Why `!important` not needed**:
- Priority classes are specific enough
- Applied directly to elements
- No conflicting styles

**Border composition**:
```css
border-left: 3px solid #28a745;
```
- `3px` = width (thicker than normal 1px)
- `solid` = style (not dashed/dotted)
- `#28a745` = color (Bootstrap green)

### Background with Opacity

**Why `rgba()` with low opacity**:
```css
background-color: rgba(40, 167, 69, 0.05);
```
- `40, 167, 69` = RGB for green
- `0.05` = 5% opacity (very subtle)
- **Result**: Barely visible tint, not overwhelming

---

## 💡 Simple Explanations

### Priority badge positioning
```css
margin-left: 8px;
```
**Why**: Space between field label and badge

### Uppercase text
```css
text-transform: uppercase;
```
**Why**: "REQUIRED" looks more important than "Required"

### Border-left vs border
```css
border-left: 3px solid #color;
```
**Why**: Only left border creates clean "highlight" effect without boxing in text

---

## 💡 Comparison to Edit Mode

| Feature | Edit Mode | View Mode |
|---------|-----------|-----------|
| Priority badges | Hidden (shown as dropdown) | Visible (colored badges) |
| Field borders | Show during editing | Always shown if priority set |
| Priority changes | Interactive dropdown | Read-only display |
| Custom filter | Not needed | `priority_display` used |
| Background color | Applied on priority change | Always applied if priority exists |

---

## ⚠️ Important Notes

### Why both badge AND border?

**Badge**: Shows priority at a glance  
**Border + Background**: Highlights the actual value

**Together**: Clear visual hierarchy

```
Label: [BADGE] ← What importance level
Value: ┃ Data  ← The actual data (also highlighted)
```

### Priority data flow

**Database** (JSON):
```json
"field_priorities": {
  "manufacturer_name": "required"
}
```

**Django view** (passes to template):
```python
context = {'spec': spec}
```

**Template** (renders):
```html
<span class="priority-badge required">REQUIRED</span>
<div class="detail-value priority-required">Siemens</div>
```

**CSS** (styles):
```css
.priority-badge.required { /* green badge */ }
.detail-value.priority-required { /* green border */ }
```

### Component priority structure

**Each level has TWO priorities**:
- `namePriority` - For the component name itself
- `descriptionPriority` - For the description/details

**Why separate**: 
- Name might be required (must match exactly)
- Description might be preferred (details should be similar)
- Gives more flexibility in specs

---

## 🐛 Troubleshooting

**Priority badges not showing?**
- Check: `{% load spec_filters %}` at top of template
- Check: `specs/templatetags/spec_filters.py` exists
- Check: `specs/templatetags/__init__.py` exists (can be empty)
- Check: Server restarted after creating filter

**Wrong colors showing?**
- Check: Priority value is exactly `"required"`, `"preferred"`, or `"not_specified"`
- Check: CSS classes match priority values
- Check: `view_spec.css` loaded correctly

**Components not showing priorities?**
- Check: Database has `namePriority` and `descriptionPriority` fields
- Check: Migration ran to update existing data
- Check: Template loops through all subcomponent levels

**Borders not visible?**
- Check: `.detail-value` has priority class
- Check: CSS `border-left` properties not overridden
- Check: Browser developer tools for computed styles

---

**Last Updated**: January 22, 2026