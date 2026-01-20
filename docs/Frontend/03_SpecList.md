# spec_list.js - Search & Sort Reference

Simple guide for the list page JavaScript.

---

## What This File Does

- Search specs as you type
- Filter by draft/all
- Show "no results" message
- Confirm before deleting

---

## The Pieces

### 1. Search Box
**Element**: `#searchInput`  
**What it searches**: Title, UMDNS number, UMDNS Term

### 2. Filter Dropdown
**Element**: `#filterStatus`  
**Options**: All / Drafts Only

### 3. Spec Cards
**Element**: `.spec-card`  
**What shows/hides**: Individual specification cards

---

## How Search Works

### When page loads:
```javascript
Get search box
Get filter toggle
Get all spec cards
Listen for typing in search box
Listen for filter changes
```

### When user types "siemens":

**Step 1 - Get what user typed**
```javascript
searchTerm = "siemens" (lowercase)
```

**Step 2 - Loop through each card**
```javascript
For Card #1:
  Get title: "Siemens CT Scanner"
  Get UMDNS: "122345"  
  Get UMDNS_Term: "CT Scanner"
  
  Does "siemens" appear in any of these? YES! ✓
  → Show this card
```

```javascript
For Card #2:
  Get title: "GE MRI Scanner"
  Get UMDNS: "671890"
  Get UMDNS: "MRI Scanner"
  
  Does "siemens" appear in any of these? NO! ✗
  → Hide this card
```

**Step 3 - Check if any cards visible**
```javascript
If no cards showing:
  Show "No results found" message
```

---

## How Filter Works

### Filter: "All" (default)
```javascript
Show all cards (drafts + complete)
```

### Filter: "Drafts Only"
```javascript
For each card:
  Does it have a .draft-badge? 
    YES → Show
    NO → Hide
```

---


## "No Results" Message

**When it shows**:
```javascript
Count visible cards
If count = 0:
  Show message: "🔍 No specifications found"
```

**What it looks like**:
```
    🔍
No specifications found
Try adjusting your search or filter criteria
```

---

## How Sort Works

### Sort by Name (A→Z)
```javascript
Get all cards
Sort alphabetically by title
Put them back in new order

Example:
  Before: [Zebra, Apple, Beta]
  After:  [Apple, Beta, Zebra]
```

### Sort by Newest First
```javascript
Get all cards
Get creation date from each card
Sort: newest → oldest

Example:
  Card A: Jan 10
  Card B: Jan 19 ← newest
  Card C: Jan 15
  
  Result: [B, C, A]
```

### Sort by Oldest First
```javascript
Same as newest, but reversed

Example:
  Card A: Jan 10 ← oldest
  Card B: Jan 19
  Card C: Jan 15
  
  Result: [A, C, B]
```

---

## Delete Confirmation

**When user clicks "Delete" button**:

```javascript
Show popup: "Are you sure you want to delete this? 
             This action cannot be undone."

User clicks "Cancel" → Nothing happens
User clicks "OK" → Go to delete page
```

---

## What Each Function Does

### `filterSpecs()`
**When called**: Every time user types or changes filter

**Job**:
1. Get search term
2. Get filter selection
3. Check each card if it matches
4. Show matching cards, hide others
5. Show "no results" if needed

---

### `updateEmptyState()`
**When called**: After filtering

**Job**:
1. Count visible cards
2. If 0 → show "no results" message
3. If >0 → hide "no results" message

---

### `sortSpecs(criteria)`
**When called**: User clicks sort button

**Parameters**: 
- `'name'` = Sort A→Z
- `'date-newest'` = Newest first
- `'date-oldest'` = Oldest first

**Job**:
1. Get all cards as array
2. Sort array based on criteria
3. Put cards back in sorted order

---

## HTML Structure

### Search Box
```html
<input id="searchInput" type="text" placeholder="Search...">
```

### Filter Dropdown
```html
<select id="filterStatus">
  <option value="all">All</option>
  <option value="draft">Drafts Only</option>
  <option value="complete">Complete Only</option>
</select>
```

### Spec Card
```html
<div class="spec-card">
  <h3 class="spec-title">Siemens CT Scanner</h3>
  <p data-umdns>UMDNS: 12-345</p>
  <p data-manufacturer>Siemens</p>
  <p data-created="2026-01-19">Created: Jan 19</p>
  <span class="draft-badge">DRAFT</span>
</div>
```

### Sort Buttons
```html
<button onclick="sortSpecs('name')">Sort A-Z</button>
<button onclick="sortSpecs('date-newest')">Newest First</button>
<button onclick="sortSpecs('date-oldest')">Oldest First</button>
```

---

**Last Updated**: January 19, 2026
