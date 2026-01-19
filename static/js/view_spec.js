// ========================================
// COMPARISON PANEL (READ-ONLY MODE)
// ========================================

const comparisonPanel = document.getElementById('comparisonPanel');
const comparisonToggle = document.getElementById('comparisonToggle');
const closeComparison = document.getElementById('closeComparison');
const compTableHeader = document.getElementById('compTableHeader');
const compTableBody = document.getElementById('compTableBody');

// Toggle panel open/close
comparisonToggle.addEventListener('click', () => {
  const currentWidth = comparisonPanel.offsetWidth;
  
  if (comparisonPanel.classList.contains('open')) {
    comparisonPanel.classList.remove('open');
    comparisonPanel.style.right = `-${currentWidth}px`;
    comparisonToggle.style.right = '0px';
  } else {
    comparisonPanel.classList.add('open');
    comparisonPanel.style.right = '0px';
    comparisonToggle.style.right = `${currentWidth}px`;
  }
});

closeComparison.addEventListener('click', () => {
  const currentWidth = comparisonPanel.offsetWidth;
  comparisonPanel.classList.remove('open');
  comparisonPanel.style.right = `-${currentWidth}px`;
  comparisonToggle.style.right = '0px';
});

// Load comparison data from localStorage (READ-ONLY)
function loadComparisonData() {
  const savedData = localStorage.getItem('comparisonTableData');
  if (!savedData) {
    document.getElementById('emptyState').style.display = 'block';
    return;
  }
  
  try {
    const data = JSON.parse(savedData);
    
    document.getElementById('emptyState').style.display = 'none';
    
    compTableHeader.innerHTML = '';
    compTableBody.innerHTML = '';
    
    data.headers.forEach((headerText, index) => {
      const th = document.createElement('th');
      if (index === 0) {
        th.style.width = '150px';
      }
      th.innerHTML = `<div class="view-cell">${escapeHtml(headerText)}</div>`;
      compTableHeader.appendChild(th);
    });
    
    data.rows.forEach(rowData => {
      const tr = document.createElement('tr');
      rowData.forEach((cellValue) => {
        const td = document.createElement('td');
        td.innerHTML = `<div class="view-cell">${escapeHtml(cellValue) || '-'}</div>`;
        tr.appendChild(td);
      });
      compTableBody.appendChild(tr);
    });
  } catch (e) {
    console.error('Error loading comparison data:', e);
  }
}

function escapeHtml(text) {
  const div = document.createElement('div');
  div.textContent = text;
  return div.innerHTML;
}

loadComparisonData();

// ========================================
// RESIZABLE COMPARISON PANEL
// ========================================

const resizeHandle = document.getElementById('resizeHandle');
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
    comparisonPanel.style.width = `${newWidth}px`;
    
    if (comparisonPanel.classList.contains('open')) {
      comparisonPanel.style.right = '0px';
      comparisonToggle.style.right = `${newWidth}px`;
    } else {
      comparisonPanel.style.right = `-${newWidth}px`;
      comparisonToggle.style.right = '0px';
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
  }
}