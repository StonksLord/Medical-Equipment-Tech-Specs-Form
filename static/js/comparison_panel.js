// ========================================
// COMPARISON PANEL MODULE
// ========================================

const ComparisonPanel = (function() {
  // Panel mode: 'edit' or 'view'
  let panelMode = 'edit';
  
  // DOM Elements
  const comparisonPanel = document.getElementById('comparisonPanel');
  const comparisonToggle = document.getElementById('comparisonToggle');
  const closeComparison = document.getElementById('closeComparison');
  const compTableHeader = document.getElementById('compTableHeader');
  const compTableBody = document.getElementById('compTableBody');
  
  // Set panel mode from data attribute
  if (comparisonPanel) {
    panelMode = comparisonPanel.dataset.mode || 'edit';
  }
  
  // Edit mode elements
  const addCompRow = document.getElementById('addCompRow');
  const addCompColumn = document.getElementById('addCompColumn');
  const clearComparison = document.getElementById('clearComparison');
  const saveComparison = document.getElementById('saveComparison');
  
  // State
  let compColumnCount = 1;
  let compRowCount = 1;
  
  // ========================================
  // TOGGLE PANEL OPEN/CLOSE
  // ========================================
  
  function togglePanel() {
  const panelWidth = comparisonPanel.offsetWidth;
  
  if (comparisonPanel.classList.contains('open')) {
    comparisonPanel.classList.remove('open');
    comparisonToggle.classList.remove('panel-open');
    // Force the panel to move off-screen by its current width
    comparisonPanel.style.right = `-${panelWidth}px`;
  } else {
    comparisonPanel.classList.add('open');
    comparisonToggle.classList.add('panel-open');
    // Force the panel to be fully visible
    comparisonPanel.style.right = '0px';
  }
}

function closePanel() {
  const panelWidth = comparisonPanel.offsetWidth;
  comparisonPanel.classList.remove('open');
  comparisonToggle.classList.remove('panel-open');
  // Force the panel to move off-screen by its current width
  comparisonPanel.style.right = `-${panelWidth}px`;
}
  
  // ========================================
  // EDIT MODE FUNCTIONS
  // ========================================
  
  function addColumn() {
    if (panelMode !== 'edit') return;
    
    compColumnCount++;
    
    const headerCell = document.createElement('th');
    headerCell.innerHTML = `
      <input type="text" placeholder="Value ${compColumnCount}" value="Value ${compColumnCount}">
      <div class="cell-actions">
        <button type="button" class="btn btn-danger btn-sm" onclick="ComparisonPanel.removeColumn(${compColumnCount})">Remove</button>
      </div>
    `;
    headerCell.setAttribute('data-col-id', compColumnCount);
    compTableHeader.appendChild(headerCell);
    
    document.querySelectorAll('#compTableBody tr').forEach(row => {
      const cell = document.createElement('td');
      cell.setAttribute('data-col-id', compColumnCount);
      cell.innerHTML = '<textarea rows="2" placeholder="Enter value"></textarea>';
      row.appendChild(cell);
    });
    
    saveData();
  }
  
  function addRow() {
    if (panelMode !== 'edit') return;
    
    compRowCount++;
    const row = document.createElement('tr');
    
    const nameCell = document.createElement('td');
    nameCell.innerHTML = '<input type="text" placeholder="Enter specification name">';
    row.appendChild(nameCell);
    
    const columnCount = compTableHeader.children.length - 1;
    for (let i = 0; i < columnCount; i++) {
      const cell = document.createElement('td');
      const colId = compTableHeader.children[i + 1].getAttribute('data-col-id');
      cell.setAttribute('data-col-id', colId);
      cell.innerHTML = '<textarea rows="2" placeholder="Enter value"></textarea>';
      row.appendChild(cell);
    }
    
    compTableBody.appendChild(row);
    saveData();
  }
  
  function removeColumn(colId) {
    if (panelMode !== 'edit') return;
    
    document.querySelector(`#compTableHeader th[data-col-id="${colId}"]`)?.remove();
    document.querySelectorAll(`#compTableBody td[data-col-id="${colId}"]`).forEach(cell => {
      cell.remove();
    });
    
    saveData();
  }
  
  function clearAll() {
    if (panelMode !== 'edit') return;
    
    if (confirm('Are you sure you want to clear all comparison data?')) {
      compColumnCount = 1;
      compRowCount = 1;
      
      compTableHeader.innerHTML = `
        <th style="width: 150px;">
          <input type="text" placeholder="Specification" value="Specification">
        </th>
        <th data-col-id="1">
          <input type="text" placeholder="Value 1" value="Value 1">
          <div class="cell-actions">
            <button type="button" class="btn btn-danger btn-sm" onclick="ComparisonPanel.removeColumn(1)">Remove</button>
          </div>
        </th>
      `;
      
      compTableBody.innerHTML = `
        <tr>
          <td>
            <input type="text" placeholder="Enter specification name">
          </td>
          <td data-col-id="1">
            <textarea rows="2" placeholder="Enter value"></textarea>
          </td>
        </tr>
      `;
      
      localStorage.removeItem('comparisonTableData');
    }
  }
  
  // ========================================
  // DATA PERSISTENCE
  // ========================================
  
  function saveData() {
    const data = {
      headers: [],
      rows: []
    };
    
    compTableHeader.querySelectorAll('th input').forEach(input => {
      data.headers.push(input.value);
    });
    
    compTableBody.querySelectorAll('tr').forEach(row => {
      const rowData = [];
      row.querySelectorAll('input, textarea').forEach(input => {
        rowData.push(input.value);
      });
      data.rows.push(rowData);
    });
    
    localStorage.setItem('comparisonTableData', JSON.stringify(data));
  }
  
  function loadData() {
    const savedData = localStorage.getItem('comparisonTableData');
    if (!savedData) {
      if (panelMode === 'view') {
        const emptyState = document.getElementById('emptyState');
        if (emptyState) emptyState.style.display = 'block';
      }
      return;
    }
    
    try {
      const data = JSON.parse(savedData);
      
      if (panelMode === 'view') {
        const emptyState = document.getElementById('emptyState');
        if (emptyState) emptyState.style.display = 'none';
      }
      
      compTableHeader.innerHTML = '';
      compTableBody.innerHTML = '';
      
      data.headers.forEach((headerText, index) => {
        const th = document.createElement('th');
        if (index === 0) {
          th.style.width = '150px';
        }
        
        if (panelMode === 'view') {
          th.innerHTML = `<div class="view-cell">${escapeHtml(headerText)}</div>`;
        } else {
          if (index === 0) {
            th.innerHTML = `<input type="text" value="${escapeHtml(headerText)}">`;
          } else {
            th.setAttribute('data-col-id', index);
            th.innerHTML = `
              <input type="text" value="${escapeHtml(headerText)}">
              <div class="cell-actions">
                <button type="button" class="btn btn-danger btn-sm" onclick="ComparisonPanel.removeColumn(${index})">Remove</button>
              </div>
            `;
          }
        }
        compTableHeader.appendChild(th);
      });
      
      data.rows.forEach(rowData => {
        const tr = document.createElement('tr');
        rowData.forEach((cellValue, index) => {
          const td = document.createElement('td');
          
          if (panelMode === 'view') {
            td.innerHTML = `<div class="view-cell">${escapeHtml(cellValue) || '-'}</div>`;
          } else {
            if (index === 0) {
              td.innerHTML = `<input type="text" value="${escapeHtml(cellValue)}">`;
            } else {
              const colId = compTableHeader.children[index]?.getAttribute('data-col-id') || index;
              td.setAttribute('data-col-id', colId);
              td.innerHTML = `<textarea rows="2">${escapeHtml(cellValue)}</textarea>`;
            }
          }
          tr.appendChild(td);
        });
        compTableBody.appendChild(tr);
      });
      
      if (panelMode === 'edit') {
        compColumnCount = data.headers.length - 1;
        compRowCount = data.rows.length;
      }
    } catch (e) {
      console.error('Error loading comparison data:', e);
    }
  }
  
  function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
  }
  
  // ========================================
  // RESIZE FUNCTIONALITY
  // ========================================
  
  function initResize() {
    const resizeHandle = document.getElementById('resizeHandle');
    if (!resizeHandle) return;
    
    let isResizing = false;
    let lastDownX = 0;
    
    resizeHandle.addEventListener('mousedown', (e) => {
      isResizing = true;
      lastDownX = e.clientX;
      document.body.style.cursor = 'ew-resize';
      document.body.style.userSelect = 'none';
      comparisonPanel.style.transition = 'none';
      e.stopPropagation();
    });
    
    document.addEventListener('mousemove', (e) => {
      if (!isResizing) return;
      
      const deltaX = lastDownX - e.clientX;
      const currentWidth = comparisonPanel.offsetWidth;
      const newWidth = currentWidth + deltaX;
      
      const minWidth = 350;
      const maxWidth = window.innerWidth * 0.8;
      
      if (newWidth >= minWidth && newWidth <= maxWidth) {
        // Set panel width
        comparisonPanel.style.width = `${newWidth}px`;
        
        // Set CSS custom property for button position
        document.documentElement.style.setProperty('--panel-width', `${newWidth}px`);
        
        if (comparisonPanel.classList.contains('open')) {
          comparisonPanel.style.right = '0px';
        } else {
          comparisonPanel.style.right = `-${newWidth}px`;
        }
        
        lastDownX = e.clientX;
        localStorage.setItem('comparisonPanelWidth', newWidth);
      }
    });
    
    document.addEventListener('mouseup', () => {
      if (isResizing) {
        isResizing = false;
        document.body.style.cursor = '';
        document.body.style.userSelect = '';
        
        setTimeout(() => {
          comparisonPanel.style.transition = 'right 0.3s ease';
        }, 50);
      }
    });
    
    // Load saved width
    const savedWidth = localStorage.getItem('comparisonPanelWidth');
    if (savedWidth) {
      const width = parseInt(savedWidth);
      const minWidth = 350;
      const maxWidth = window.innerWidth * 0.8;
      
      if (width >= minWidth && width <= maxWidth) {
        comparisonPanel.style.width = `${width}px`;
        comparisonPanel.style.right = `-${width}px`;
        // Set CSS custom property
        document.documentElement.style.setProperty('--panel-width', `${width}px`);
      }
    }
  }
  
  // ========================================
  // INITIALIZATION
  // ========================================
  
  function init() {
    if (!comparisonPanel || !comparisonToggle || !closeComparison) {
      console.error('Comparison panel elements not found');
      return;
    }
    
    // Event listeners
    comparisonToggle.addEventListener('click', togglePanel);
    closeComparison.addEventListener('click', closePanel);
    
    // Edit mode event listeners
    if (panelMode === 'edit') {
      addCompRow?.addEventListener('click', addRow);
      addCompColumn?.addEventListener('click', addColumn);
      clearComparison?.addEventListener('click', clearAll);
      saveComparison?.addEventListener('click', () => {
        saveData();
        alert('✓ Comparison table saved to browser storage!');
      });
      
      // Auto-save on input
      const compTable = document.getElementById('comparisonTable');
      if (compTable) {
        compTable.addEventListener('input', saveData);
      }
    }
    
    // Initialize resize
    initResize();
    
    // Load saved data
    loadData();
  }
  
  // Auto-initialize when DOM is ready
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
  
  // Public API
  return {
    removeColumn: removeColumn,
    saveData: saveData,
    loadData: loadData
  };
})();

// Make removeColumn available globally for onclick handlers
window.removeCompColumn = ComparisonPanel.removeColumn;