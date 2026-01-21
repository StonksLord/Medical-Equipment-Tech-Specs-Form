# view_spec.js - View Page Reference

Simple guide for the read-only view page JavaScript.

---

## 🎯 What This File Does

- Opens/closes comparison table panel
- Shows comparison data (read-only)
- Resizes panel by dragging
- Saves panel width preference

---

## 📦 The Elements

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

## 🔘 Opening the Panel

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

## ❌ Closing the Panel

**When user clicks X button**:

```javascript
Get current panel width
Close panel (remove 'open' class)
Slide off screen: right = -(width)px
Move button to edge: right = 0px
```

**Result**: Panel slides out, button returns to edge

---

## 📂 Loading Comparison Data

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

## 🛡️ Security: `escapeHtml(text)`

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

## 📏 Resizing the Panel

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

## 💾 Saving Panel Width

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

## 🔄 Loading Saved Width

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

## 🎨 Data Flow Example

### User loads view page with comparison data

**Step 1 - Page loads**:
```javascript
DOMContentLoaded fires
Call loadComparisonData()
```

**Step 2 - Load data from localStorage**:
```javascript
localStorage has:
{
  "headers": ["Spec", "Siemens", "GE"],
  "rows": [
    ["Weight", "250kg", "300kg"],
    ["Power", "220V", "240V"]
  ]
}
```

**Step 3 - Build table**:
```html
<table>
  <thead>
    <tr>
      <th><div class="view-cell">Spec</div></th>
      <th><div class="view-cell">Siemens</div></th>
      <th><div class="view-cell">GE</div></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><div class="view-cell">Weight</div></td>
      <td><div class="view-cell">250kg</div></td>
      <td><div class="view-cell">300kg</div></td>
    </tr>
    <tr>
      <td><div class="view-cell">Power</div></td>
      <td><div class="view-cell">220V</div></td>
      <td><div class="view-cell">240V</div></td>
    </tr>
  </tbody>
</table>
```

**Step 4 - User clicks toggle**:
```javascript
Panel slides in from right
Table is visible and read-only
```

---

## 🔍 Simple Explanations

### Read-only cells
```html
<div class="view-cell">250kg</div>
```
**What it means**: Just shows text, no input fields  
**Why**: This is view mode, not edit mode

---

### Panel position
```javascript
right: 0px     // Panel visible (on screen)
right: -450px  // Panel hidden (off screen to right)
```

---

### Toggle button position
```javascript
right: 0px     // Button at edge (panel closed)
right: 450px   // Button moves with panel (panel open)
```

---

### localStorage
```javascript
localStorage.setItem('key', 'value')  // Save
localStorage.getItem('key')           // Load
```
**Why**: Remembers settings between page visits

---

## 💡 Key Differences from Edit Mode

| Feature | Edit Mode | View Mode |
|---------|-----------|-----------|
| Table cells | `<input>` / `<textarea>` | `<div class="view-cell">` |
| Add buttons | Yes (add rows/columns) | No |
| Remove buttons | Yes | No |
| Save data | On form submit | Not needed |
| Data source | Database → JSON → form | localStorage only |

---

## ⚠️ Important Notes

### Why localStorage?
In view mode, comparison data comes from localStorage, NOT database:
- Fast to load
- No server request needed
- Works even if spec deleted

### Read-only styling
The `.view-cell` class makes data look like plain text:
- No borders
- No background
- Just clean display

### Resize limits
- **Minimum**: 350px (content stays readable)
- **Maximum**: 80% of screen (main content visible)

### Transition timing
```javascript
Turn OFF transition: When starting drag
Turn ON transition: 50ms after drag ends
```
**Why**: Smooth resize while dragging, smooth slide when opening/closing

---

## 🐛 Troubleshooting

**Panel won't open?**
- Check: `#comparisonPanel` exists
- Check: Bootstrap CSS loaded
- Check console for errors

**No comparison data showing?**
- Check: localStorage has 'comparisonTableData'
- Check: Data is valid JSON
- Check: `loadComparisonData()` runs

**Can't resize panel?**
- Check: `#resizeHandle` exists
- Check: Mouse events attached
- Check: Not in mobile view

**Panel size not saving?**
- Check: localStorage enabled in browser
- Check: Not in private/incognito mode
- Check: `localStorage.setItem()` called on resize

---

## 🔮 Future Improvements

- [ ] Export table to PDF/Excel
- [ ] Print-friendly view
- [ ] Copy table data to clipboard
- [ ] Zoom in/out on table
- [ ] Search within table data

---

**Last Updated**: January 19, 2026

---

**Summary**:
- Click button → Panel slides in
- Shows comparison table (read-only)
- Drag edge → Resize panel
- Width saved → Remembers preference
- Simple, clean, fast!