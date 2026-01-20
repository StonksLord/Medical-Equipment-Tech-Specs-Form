# comparison_panel.js Function Reference

Documentation for the comparison table panel functionality.

---

## Global Variables

### `columnCount`
**Type**: Number  
**Initial Value**: `1`  
**Purpose**: Tracks how many columns (model comparisons) exist  
**Used by**: `addCompColumn()`, `clearComparison()`, `loadComparisonData()`

### `panel`
**Type**: DOM Element  
**Value**: `document.getElementById('comparisonPanel')`  
**Purpose**: Reference to the main panel container  
**Used by**: Toggle, resize, position functions

### `panelMode`
**Type**: String (`'edit'` or `'view'`)  
**Value**: Gets from `panel.dataset.mode` or defaults to `'edit'`  
**Purpose**: Determines if panel is editable or read-only  
**Set by**: Template (`{% include 'partials/comparison_panel.html' with panel_mode='edit' %}`)

### `toggleBtn`
**Type**: DOM Element  
**Value**: `document.getElementById('comparisonToggle')`  
**Purpose**: The vertical "📊 COMPARISON TABLE" button on right side

### `closeBtn`
**Type**: DOM Element  
**Value**: `document.getElementById('closeComparison')`  
**Purpose**: The X button to close the panel

### `resizeHandle`
**Type**: DOM Element  
**Value**: `document.getElementById('resizeHandle')`  
**Purpose**: The draggable edge to resize panel width

---

## `updateToggleButtonPosition()`

**Purpose**: Moves the toggle button to correct position when panel opens/closes

**Called by**:
- Panel toggle click
- Panel close click
- Window resize
- DOMContentLoaded

**Logic**:
```javascript
If panel is open:
  → Move button to left edge of panel
  → toggleBtn.style.right = panelWidth + 'px'
Else:
  → Move button to screen edge
  → toggleBtn.style.right = '0px'
```

**Why it exists**: Button should be visible whether panel is open or closed

**No parameters, no return value**

---

## Panel Toggle Event Listener

**Element**: `toggleBtn` (the vertical button)  
**Event**: `click`

**What it does**:
1. Toggles `open` class on panel (triggers CSS slide animation)
2. Waits 10ms for CSS transition to start
3. Updates button position

**Code**:
```javascript
panel.classList.toggle('open');
setTimeout(() => updateToggleButtonPosition(), 10);
```

**Result**: Panel slides in/out from right side

---

## ❌ Panel Close Event Listener

**Element**: `closeBtn` (the X button)  
**Event**: `click`

**What it does**:
1. Removes `open` class (closes panel)
2. Resets panel width to default `450px`
3. Updates button position immediately

**Why reset width**: User may have resized panel - closing should reset it

**Result**: Panel slides out, resets to default size

---

## Resize Handler (Drag to Resize)

**Element**: `resizeHandle`  
**Events**: `mousedown`, `mousemove`, `mouseup`

**Purpose**: Let user drag left edge of panel to resize width

### How it works:

**On mousedown** (user starts dragging):
- Set `isResizing = true`
- Record starting X position and panel width
- Change cursor to `ew-resize` (⟷)
- Disable text selection

**On mousemove** (while dragging):
- Calculate how far mouse moved: `deltaX = startX - e.clientX`
- Calculate new width: `newWidth = startWidth + deltaX`
- Constrain between min (350px) and max (80% viewport)
- Update panel width
- Update toggle button position in real-time

**On mouseup** (user stops dragging):
- Set `isResizing = false`
- Restore normal cursor
- Re-enable text selection

**Result**: Smooth draggable resize with limits

---

## Window Resize Event Listener

**Event**: `resize`  
**What it does**: Updates toggle button position when window size changes  
**Why**: Panel width might change relative to viewport

---

## Add Column Button (Edit Mode Only)

**Element**: `addCompColumn` button  
**Event**: `click`  
**Mode**: Only active when `panelMode === 'edit'`

**What it does**:
1. Increment `columnCount`
2. Add new header cell:
   - Input field: "Value {count}"
   - Remove button
3. Add new cell to every existing row:
   - Textarea for value input

**HTML Generated**:
```html
<!-- Header -->
<th>
  <input type="text" value="Value 2">
  <button onclick="removeCompColumn(2)">Remove</button>
</th>

<!-- Each row gets: -->
<td>
  <textarea rows="2" placeholder="Enter value"></textarea>
</td>
```

**Result**: New column added to compare another model

---

## ➕ Add Row Button (Edit Mode Only)

**Element**: `addCompRow` button  
**Event**: `click`  
**Mode**: Only active when `panelMode === 'edit'`

**What it does**:
1. Count current columns
2. Create new row (`<tr>`)
3. For each column:
   - First column (index 0): Text input for spec name
   - Other columns: Textarea for values
4. Add remove button as last cell

**HTML Generated**:
```html
<tr>
  <td><input type="text" placeholder="Enter specification name"></td>
  <td><textarea rows="2" placeholder="Enter value"></textarea></td>
  <td><textarea rows="2" placeholder="Enter value"></textarea></td>
  <td><button onclick="removeCompRow(this)">Remove</button></td>
</tr>
```

**Result**: New row added to compare another specification

---

## Clear All Button (Edit Mode Only)

**Element**: `clearComparison` button  
**Event**: `click`  
**Mode**: Only active when `panelMode === 'edit'`

**What it does**:
1. Shows confirmation dialog
2. If confirmed:
   - Resets table body to single empty row
   - Resets header to "Specification" and "Value 1"
   - Resets `columnCount = 1`

**Safety**: Requires user confirmation before clearing

**Result**: Table reset to initial state (1 column, 1 row)

---

## `serializeComparisonTable()`

**Purpose**: Convert table data to JSON format for database storage

**Returns**: Object with structure:
```javascript
{
  headers: ["Specification", "Model A", "Model B"],
  rows: [
    ["Weight", "250kg", "300kg"],
    ["Dimensions", "1500x800", "1600x900"]
  ]
}
```

**How it works**:
1. Loop through `#compTableHeader th input` → get header values
2. Loop through `#compTableBody tr` → get each row
3. For each row, loop through `input, textarea` → get cell values
4. Only include rows with at least one non-empty cell

**Called by**: 
- Main form submission (`spec_form.js`)
- "Save & Leave" in unsaved changes modal

**Made global**: `window.serializeComparisonTable = serializeComparisonTable`

---

## `loadComparisonData(data)`

**Purpose**: Populate table from saved database data

**Parameters**:
- `data` (Object): Contains `headers` array and `rows` 2D array

**Called by**: 
- DOMContentLoaded (if `window.existingComparisonData` exists)
- Manual loading when editing existing spec

**Two modes**:

### View Mode (`panelMode === 'view'`):
- Creates read-only cells with `<div class="view-cell">`
- No input fields, no remove buttons
- Hides empty state message

**HTML Generated**:
```html
<th><div class="view-cell">Specification</div></th>
<td><div class="view-cell">250kg</div></td>
```

### Edit Mode (`panelMode === 'edit'`):
- Creates editable inputs and textareas
- Adds remove buttons for columns/rows
- Updates `columnCount`

**HTML Generated**:
```html
<th>
  <input type="text" value="Model A">
  <button onclick="removeCompColumn(1)">Remove</button>
</th>
<td><textarea>250kg</textarea></td>
```

**Made global**: `window.loadComparisonData = loadComparisonData`

---

## `removeCompColumn(colIndex)`

**Purpose**: Delete a specific column from the table

**Parameters**:
- `colIndex` (Number): Index of column to remove (0-based)

**What it does**:
1. Shows confirmation dialog
2. If confirmed:
   - Remove header at `colIndex`
   - Remove cell at `colIndex` from every row

**Safety**: Requires confirmation

**Called by**: "Remove" button in column header

**Made global**: `window.removeCompColumn = removeCompColumn`

---

## `removeCompRow(btn)`

**Purpose**: Delete a specific row from the table

**Parameters**:
- `btn` (Element): The remove button element that was clicked

**What it does**:
1. Shows confirmation dialog
2. If confirmed:
   - Finds closest `<tr>` parent
   - Removes entire row

**Safety**: Requires confirmation

**Called by**: "Remove" button in row

**Made global**: `window.removeCompRow = removeCompRow`

---

## DOMContentLoaded Event Listener

**Runs when**: Page fully loaded

**What it does**:
1. Checks if `window.existingComparisonData` exists
2. If yes → calls `loadComparisonData()` to populate table
3. Calls `updateToggleButtonPosition()` to position button correctly

**Data source**: Set by template in `spec_form_page1.html`:
```javascript
{% if spec.comparison_table_data %}
  window.existingComparisonData = {{ spec.comparison_table_data|safe }};
{% endif %}
```

---

## Integration with Main Form

### Form Submission Flow:

1. User fills comparison table
2. User clicks "Save as Draft" or "Complete Specification"
3. `spec_form.js` calls `window.serializeComparisonTable()`
4. Gets JSON data: `{headers: [...], rows: [...]}`
5. Adds hidden input to form:
```javascript
<input name="comparison_table_data" value='{"headers":[...],"rows":[...]}'>
```
6. Form submits to Django
7. Django saves JSON to `comparison_table_data` field

### Loading Flow:

1. User opens edit page
2. Template checks if `spec.comparison_table_data` exists
3. If yes, sets `window.existingComparisonData`
4. `DOMContentLoaded` fires
5. Calls `loadComparisonData(window.existingComparisonData)`
6. Table populated with saved data

---

## Data Structure Example

**Saved in database** (PostgreSQL JSON field):
```json
{
  "headers": ["Specification", "Siemens Model A", "GE Model B"],
  "rows": [
    ["Weight", "250kg", "300kg"],
    ["Dimensions", "1500x800x1200", "1600x900x1300"],
    ["Power", "220V 50Hz", "220V 60Hz"]
  ]
}
```

**Rendered in HTML**:
```html
<table>
  <thead>
    <tr>
      <th><input value="Specification"></th>
      <th><input value="Siemens Model A"><button>Remove</button></th>
      <th><input value="GE Model B"><button>Remove</button></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><input value="Weight"></td>
      <td><textarea>250kg</textarea></td>
      <td><textarea>300kg</textarea></td>
      <td><button>Remove</button></td>
    </tr>
    <!-- ... more rows ... -->
  </tbody>
</table>
```

---

## Important Notes

### Why columnCount exists:
- Tracks how many "Value" columns exist
- Used when adding new columns to number them correctly
- Reset when clearing table

### Why setTimeout in toggle:
- CSS transition needs to start before measuring new width
- 10ms delay gives browser time to apply transition

### Why global functions:
- `onclick` attributes in HTML need global scope
- Exposed via `window.functionName = functionName`

### Two modes (edit vs view):
- **Edit mode**: Used in create/edit forms
- **View mode**: Used in view page (read-only)
- Controlled by `panel_mode='edit'` or `panel_mode='view'` in template

### Resize constraints:
- **Minimum**: 350px (keeps content readable)
- **Maximum**: 80% of viewport (leaves main content visible)

---

## Known Issues

1. **Column indices**: If columns removed out of order, indices may not match
2. **No undo**: Clearing table or removing rows/columns is permanent
3. **Large tables**: Many rows/columns may cause performance issues

---

## Future Improvements

- [ ] Add undo/redo functionality
- [ ] Drag columns to reorder
- [ ] Bulk row/column operations
- [ ] Export table to CSV/Excel
- [ ] Template system (save common tables)
- [ ] Warning message for unsaved changes in table

---

**Last Updated**: January 19, 2026