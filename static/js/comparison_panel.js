/**
 * Comparison Panel for Technical Specifications
 * Stores data in database (no localStorage)
 */

// ========================================
// GLOBAL VARIABLES
// ========================================

let columnCount = 1;
const panel = document.getElementById('comparisonPanel');
const panelMode = panel?.dataset.mode || 'edit';
const toggleBtn = document.getElementById('comparisonToggle');
const closeBtn = document.getElementById('closeComparison');
const resizeHandle = document.getElementById('resizeHandle');

// ========================================
// UPDATE BUTTON POSITION
// ========================================

function updateToggleButtonPosition() {
  if (!toggleBtn || !panel) return;
  
  const isOpen = panel.classList.contains('open');
  
  if (isOpen) {
    // Panel is open - button should be at the left edge of panel
    const panelWidth = panel.offsetWidth;
    toggleBtn.style.right = `${panelWidth}px`;
  } else {
    // Panel is closed - button at screen edge
    toggleBtn.style.right = '0px';
  }
}

// ========================================
// PANEL TOGGLE & CLOSE
// ========================================

if (toggleBtn) {
  toggleBtn.addEventListener('click', () => {
    panel.classList.toggle('open');
    
    // Small delay to let CSS transition start
    setTimeout(() => {
      updateToggleButtonPosition();
    }, 10);
  });
}

if (closeBtn) {
  closeBtn.addEventListener('click', () => {
    panel.classList.remove('open');
    
    // Reset panel width to default when closing
    panel.style.width = '450px';
    
    // Update button position immediately
    updateToggleButtonPosition();
  });
}

// ========================================
// RESIZABLE PANEL (BOTH MODES)
// ========================================

if (resizeHandle) {
  let isResizing = false;
  let startX = 0;
  let startWidth = 0;
  
  resizeHandle.addEventListener('mousedown', (e) => {
    isResizing = true;
    startX = e.clientX;
    startWidth = panel.offsetWidth;
    document.body.style.cursor = 'ew-resize';
    document.body.style.userSelect = 'none';
    e.preventDefault();
  });
  
  document.addEventListener('mousemove', (e) => {
    if (!isResizing) return;
    
    const deltaX = startX - e.clientX;
    const newWidth = startWidth + deltaX;
    
    // Constrain width between 350px and 80% of viewport
    const minWidth = 350;
    const maxWidth = window.innerWidth * 0.8;
    
    if (newWidth >= minWidth && newWidth <= maxWidth) {
      panel.style.width = `${newWidth}px`;
      
      // Update toggle button position in real-time
      if (panel.classList.contains('open')) {
        toggleBtn.style.right = `${newWidth}px`;
      }
    }
  });
  
  document.addEventListener('mouseup', () => {
    if (isResizing) {
      isResizing = false;
      document.body.style.cursor = 'default';
      document.body.style.userSelect = 'auto';
    }
  });
}

// ========================================
// WINDOW RESIZE HANDLER
// ========================================

window.addEventListener('resize', () => {
  updateToggleButtonPosition();
});

// ========================================
// EDIT MODE FUNCTIONS
// ========================================

if (panelMode === 'edit') {
  
  // Add Column
  document.getElementById('addCompColumn')?.addEventListener('click', () => {
    columnCount++;
    
    // Add header
    const headerRow = document.getElementById('compTableHeader');
    const newHeader = document.createElement('th');
    newHeader.innerHTML = `
      <input type="text" placeholder="Value ${columnCount}" value="Value ${columnCount}">
      <div class="cell-actions">
        <button type="button" class="btn btn--sm btn--danger" onclick="removeCompColumn(${columnCount})">Remove</button>
      </div>
    `;
    headerRow.appendChild(newHeader);
    
    // Add cell to each body row
    const bodyRows = document.querySelectorAll('#compTableBody tr');
    bodyRows.forEach(row => {
      const newCell = document.createElement('td');
      newCell.innerHTML = '<textarea rows="2" placeholder="Enter value"></textarea>';
      row.appendChild(newCell);
    });
  });
  
  // Add Row
  document.getElementById('addCompRow')?.addEventListener('click', () => {
    const tbody = document.getElementById('compTableBody');
    const newRow = document.createElement('tr');
    
    // Get current column count
    const currentCols = document.querySelectorAll('#compTableHeader th').length;
    
    // Add cells based on current columns
    for (let i = 0; i < currentCols; i++) {
      const cell = document.createElement('td');
      if (i === 0) {
        cell.innerHTML = '<input type="text" placeholder="Enter specification name">';
      } else {
        cell.innerHTML = '<textarea rows="2" placeholder="Enter value"></textarea>';
      }
      newRow.appendChild(cell);
    }
    
    // Add remove button as last cell
    const removeCell = document.createElement('td');
    removeCell.innerHTML = '<button type="button" class="btn btn--sm btn--danger" onclick="removeCompRow(this)">Remove</button>';
    newRow.appendChild(removeCell);
    
    tbody.appendChild(newRow);
  });
  
  // Clear All
  document.getElementById('clearComparison')?.addEventListener('click', () => {
    window.confirmAction({
      title: 'Clear comparison',
      body: 'This clears every column and row in the comparison table.',
      confirmLabel: 'Clear all',
      danger: true
    }).then((ok) => {
      if (!ok) return;

      // Reset to initial state
      const tbody = document.getElementById('compTableBody');
      tbody.innerHTML = `
        <tr>
          <td><input type="text" placeholder="Enter specification name"></td>
          <td><textarea rows="2" placeholder="Enter value"></textarea></td>
        </tr>
      `;
      
      // Reset header
      const headerRow = document.getElementById('compTableHeader');
      headerRow.innerHTML = `
        <th style="width: 150px;">
          <input type="text" placeholder="Specification" value="Specification">
        </th>
        <th>
          <input type="text" placeholder="Value 1" value="Value 1">
          <div class="cell-actions">
            <button type="button" class="btn btn--sm btn--danger" onclick="removeCompColumn(1)">Remove</button>
          </div>
        </th>
      `;
      
      columnCount = 1;
    });
  });
}

// ========================================
// SERIALIZE TABLE DATA
// ========================================

function serializeComparisonTable() {
  const headers = [];
  const rows = [];
  
  // Get headers
  document.querySelectorAll('#compTableHeader th input').forEach(input => {
    headers.push(input.value);
  });
  
  // Get rows
  document.querySelectorAll('#compTableBody tr').forEach(row => {
    const rowData = [];
    row.querySelectorAll('input, textarea').forEach(field => {
      rowData.push(field.value);
    });
    if (rowData.some(val => val.trim() !== '')) {
      rows.push(rowData);
    }
  });
  
  return {
    headers,
    rows
  };
}

// Make function available globally
window.serializeComparisonTable = serializeComparisonTable;

// ========================================
// LOAD EXISTING DATA (FROM DATABASE)
// ========================================

function loadComparisonData(data) {
  if (!data || !data.headers || !data.rows) return;
  
  const headerRow = document.getElementById('compTableHeader');
  const tbody = document.getElementById('compTableBody');
  
  if (panelMode === 'view') {
    // View mode - read only
    headerRow.innerHTML = '';
    data.headers.forEach(header => {
      const th = document.createElement('th');
      th.innerHTML = `<div class="view-cell">${header || '-'}</div>`;
      headerRow.appendChild(th);
    });
    
    tbody.innerHTML = '';
    data.rows.forEach(row => {
      const tr = document.createElement('tr');
      row.forEach(cell => {
        const td = document.createElement('td');
        td.innerHTML = `<div class="view-cell">${cell || '-'}</div>`;
        tr.appendChild(td);
      });
      tbody.appendChild(tr);
    });
    
    // Hide empty state
    const emptyState = document.getElementById('emptyState');
    if (emptyState) {
      emptyState.style.display = 'none';
    }
    
  } else {
    // Edit mode - editable
    headerRow.innerHTML = '';
    data.headers.forEach((header, index) => {
      const th = document.createElement('th');
      if (index === 0) {
        th.style.width = '150px';
        th.innerHTML = `<input type="text" placeholder="Specification" value="${header}">`;
      } else {
        th.innerHTML = `
          <input type="text" placeholder="Value ${index}" value="${header}">
          <div class="cell-actions">
            <button type="button" class="btn btn--sm btn--danger" onclick="removeCompColumn(${index})">Remove</button>
          </div>
        `;
      }
      headerRow.appendChild(th);
    });
    
    tbody.innerHTML = '';
    data.rows.forEach(row => {
      const tr = document.createElement('tr');
      row.forEach((cell, index) => {
        const td = document.createElement('td');
        if (index === 0) {
          td.innerHTML = `<input type="text" placeholder="Enter specification name" value="${cell}">`;
        } else {
          td.innerHTML = `<textarea rows="2" placeholder="Enter value">${cell}</textarea>`;
        }
        tr.appendChild(td);
      });
      
      // Add remove button
      const removeCell = document.createElement('td');
      removeCell.innerHTML = '<button type="button" class="btn btn--sm btn--danger" onclick="removeCompRow(this)">Remove</button>';
      tr.appendChild(removeCell);
      
      tbody.appendChild(tr);
    });
    
    columnCount = data.headers.length - 1;
  }
}

// ========================================
// REMOVE FUNCTIONS
// ========================================

function removeCompColumn(colIndex) {
  window.confirmAction({
    title: 'Remove column',
    body: 'This removes the column and its values from every row.',
    confirmLabel: 'Remove',
    danger: true
  }).then((ok) => {
    if (!ok) return;

    // Remove header
    const headers = document.querySelectorAll('#compTableHeader th');
    if (headers[colIndex]) {
      headers[colIndex].remove();
    }

    // Remove cells from each row
    document.querySelectorAll('#compTableBody tr').forEach(row => {
      const cells = row.querySelectorAll('td');
      if (cells[colIndex]) {
        cells[colIndex].remove();
      }
    });
  });
}

function removeCompRow(btn) {
  const row = btn.closest('tr');
  if (!row) return;

  window.confirmAction({
    title: 'Remove row',
    body: 'This removes the row from the comparison table.',
    confirmLabel: 'Remove',
    danger: true
  }).then((ok) => {
    if (ok) row.remove();
  });
}

// Make functions global
window.removeCompColumn = removeCompColumn;
window.removeCompRow = removeCompRow;
window.loadComparisonData = loadComparisonData;

// ========================================
// AUTO-LOAD DATA ON PAGE LOAD
// ========================================

document.addEventListener('DOMContentLoaded', () => {
  // Check if there's existing comparison data passed from the server
  if (window.existingComparisonData) {
    loadComparisonData(window.existingComparisonData);
  }
  
  // Initialize button position
  updateToggleButtonPosition();
});