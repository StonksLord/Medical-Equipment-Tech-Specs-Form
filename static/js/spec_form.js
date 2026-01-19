// ========================================
// UNSAVED CHANGES TRACKING
// ========================================

let formChanged = false;
let pendingNavigation = null;

// ========================================
// BACK TO LIST BUTTON
// ========================================

document.getElementById('backToListBtn').addEventListener('click', (e) => {
  e.preventDefault();
  
  if (formChanged) {
    // Show unsaved changes modal
    pendingNavigation = '/list/';
    const modal = new bootstrap.Modal(document.getElementById('unsavedChangesModal'));
    modal.show();
  } else {
    // No changes, navigate directly
    window.location.href = '/list/';
  }
});

// ========================================
// UNSAVED CHANGES MODAL HANDLERS
// ========================================

document.getElementById('leaveWithoutSaving').addEventListener('click', () => {
  formChanged = false;
  const modal = bootstrap.Modal.getInstance(document.getElementById('unsavedChangesModal'));
  modal.hide();
  
  if (pendingNavigation) {
    window.location.href = pendingNavigation;
  }
});

document.getElementById('saveAndLeave').addEventListener('click', () => {
  const modal = bootstrap.Modal.getInstance(document.getElementById('unsavedChangesModal'));
  modal.hide();
  
  // Save as draft, then navigate
  formChanged = false;
  
  const isDraftInput = document.createElement('input');
  isDraftInput.type = 'hidden';
  isDraftInput.name = 'is_draft';
  isDraftInput.value = 'true';
  isDraftInput.id = 'tempDraftInput';
  form.appendChild(isDraftInput);
  
  // Add redirect URL
  const redirectInput = document.createElement('input');
  redirectInput.type = 'hidden';
  redirectInput.name = 'redirect_to';
  redirectInput.value = pendingNavigation || '/list/';
  form.appendChild(redirectInput);
  
  form.submit();
});

// ========================================
// TOGGLE OPTIONAL FIELDS
// ========================================

const toggles = [
  { toggle: 'mdaToggle', block: 'mdaBlock', input: 'mdaInput' },
  { toggle: 'fdaToggle', block: 'fdaBlock', input: 'fdaInput' },
  { toggle: 'neaToggle', block: 'neaBlock', input: 'neaInput' },
  { toggle: 'mohToggle', block: 'mohBlock', input: 'mohInput' },
  { toggle: 'authToggle', block: 'authBlock', input: 'authInput' }
];

toggles.forEach(({ toggle, block, input }) => {
  const toggleEl = document.getElementById(toggle);
  const blockEl = document.getElementById(block);
  const inputEl = document.getElementById(input);

  if (toggleEl && blockEl && inputEl) {
    toggleEl.addEventListener('change', function() {
      if (this.checked) {
        blockEl.style.display = 'block';
        inputEl.required = true;
      } else {
        blockEl.style.display = 'none';
        inputEl.required = false;
        inputEl.value = '';
      }
    });
  }
});

// ========================================
// CUSTOM FIELDS (Device Information)
// ========================================

let customFieldCounter = 0;
const customFieldsContainer = document.getElementById('customFieldsContainer');
const addCustomFieldBtn = document.getElementById('addCustomField');

function createCustomField(name = '', value = '') {
  customFieldCounter++;
  const fieldId = `customField_${customFieldCounter}`;
  
  const fieldDiv = document.createElement('div');
  fieldDiv.className = 'custom-field-item';
  fieldDiv.id = fieldId;
  fieldDiv.innerHTML = `
    <button type="button" class="btn btn-danger btn-sm remove-custom-field" onclick="removeCustomField('${fieldId}')">
      Remove
    </button>
    <div class="row">
      <div class="col-md-4 mb-2">
        <label class="form-label">Field Name <span class="text-danger">*</span></label>
        <input type="text" class="form-control custom-field-name" placeholder="e.g., Warranty Period" value="${name}" required>
      </div>
      <div class="col-md-8 mb-2">
        <label class="form-label">Field Value</label>
        <textarea class="form-control custom-field-value" rows="2" placeholder="Enter value...">${value}</textarea>
      </div>
    </div>
  `;
  
  customFieldsContainer.appendChild(fieldDiv);
}

function removeCustomField(fieldId) {
  document.getElementById(fieldId).remove();
}

addCustomFieldBtn.addEventListener('click', () => createCustomField());

if (window.existingCustomFields && window.existingCustomFields.length > 0) {
  window.existingCustomFields.forEach(field => {
    createCustomField(field.name, field.value);
  });
}

// ========================================
// CLINICAL APPLICATIONS FIELDS
// ========================================

let clinicalFieldCounter = 0;
const clinicalFieldsContainer = document.getElementById('clinicalFieldsContainer');
const addClinicalFieldBtn = document.getElementById('addClinicalField');

function createClinicalField(name = '', value = '') {
  clinicalFieldCounter++;
  const fieldId = `clinicalField_${clinicalFieldCounter}`;
  
  const fieldDiv = document.createElement('div');
  fieldDiv.className = 'field-group-item';
  fieldDiv.id = fieldId;
  fieldDiv.innerHTML = `
    <button type="button" class="btn btn-danger btn-sm remove-field-btn" onclick="removeClinicalField('${fieldId}')">
      Remove
    </button>
    <div class="row">
      <div class="col-md-4 mb-2">
        <label class="form-label">Application/Procedure Name <span class="text-danger">*</span></label>
        <input type="text" class="form-control clinical-field-name" placeholder="e.g., Cardiac Imaging" value="${name}" required>
      </div>
      <div class="col-md-8 mb-2">
        <label class="form-label">Description</label>
        <textarea class="form-control clinical-field-value" rows="2" placeholder="Enter description...">${value}</textarea>
      </div>
    </div>
  `;
  
  clinicalFieldsContainer.appendChild(fieldDiv);
}

function removeClinicalField(fieldId) {
  document.getElementById(fieldId).remove();
}

addClinicalFieldBtn.addEventListener('click', () => createClinicalField());

if (window.existingClinicalFields && window.existingClinicalFields.length > 0) {
  window.existingClinicalFields.forEach(field => {
    createClinicalField(field.name, field.value);
  });
}

// ========================================
// ACCESSORIES REQUIRED FIELDS
// ========================================

let accessoriesFieldCounter = 0;
const accessoriesFieldsContainer = document.getElementById('accessoriesFieldsContainer');
const addAccessoriesFieldBtn = document.getElementById('addAccessoriesField');

function createAccessoriesField(name = '', value = '') {
  accessoriesFieldCounter++;
  const fieldId = `accessoriesField_${accessoriesFieldCounter}`;
  
  const fieldDiv = document.createElement('div');
  fieldDiv.className = 'field-group-item';
  fieldDiv.id = fieldId;
  fieldDiv.innerHTML = `
    <button type="button" class="btn btn-danger btn-sm remove-field-btn" onclick="removeAccessoriesField('${fieldId}')">
      Remove
    </button>
    <div class="row">
      <div class="col-md-4 mb-2">
        <label class="form-label">Clinical Application <span class="text-danger">*</span></label>
        <input type="text" class="form-control accessories-field-name" placeholder="e.g., General Surgery" value="${name}" required>
      </div>
      <div class="col-md-8 mb-2">
        <label class="form-label">Accessories Required</label>
        <textarea class="form-control accessories-field-value" rows="2" placeholder="List required accessories...">${value}</textarea>
      </div>
    </div>
  `;
  
  accessoriesFieldsContainer.appendChild(fieldDiv);
}

function removeAccessoriesField(fieldId) {
  document.getElementById(fieldId).remove();
}

addAccessoriesFieldBtn.addEventListener('click', () => createAccessoriesField());

if (window.existingAccessoriesFields && window.existingAccessoriesFields.length > 0) {
  window.existingAccessoriesFields.forEach(field => {
    createAccessoriesField(field.name, field.value);
  });
}

// ========================================
// START-UP CONSUMABLES FIELDS
// ========================================

let startupFieldCounter = 0;
const startupFieldsContainer = document.getElementById('startupFieldsContainer');
const addStartupFieldBtn = document.getElementById('addStartupField');

function createStartupField(name = '', value = '') {
  startupFieldCounter++;
  const fieldId = `startupField_${startupFieldCounter}`;
  
  const fieldDiv = document.createElement('div');
  fieldDiv.className = 'field-group-item';
  fieldDiv.id = fieldId;
  fieldDiv.innerHTML = `
    <button type="button" class="btn btn-danger btn-sm remove-field-btn" onclick="removeStartupField('${fieldId}')">
      Remove
    </button>
    <div class="row">
      <div class="col-md-4 mb-2">
        <label class="form-label">Consumable Name <span class="text-danger">*</span></label>
        <input type="text" class="form-control startup-field-name" placeholder="e.g., Contrast Media" value="${name}" required>
      </div>
      <div class="col-md-8 mb-2">
        <label class="form-label">Details/Quantity</label>
        <textarea class="form-control startup-field-value" rows="2" placeholder="Enter details and quantity...">${value}</textarea>
      </div>
    </div>
  `;
  
  startupFieldsContainer.appendChild(fieldDiv);
}

function removeStartupField(fieldId) {
  document.getElementById(fieldId).remove();
}

addStartupFieldBtn.addEventListener('click', () => createStartupField());

if (window.existingStartupFields && window.existingStartupFields.length > 0) {
  window.existingStartupFields.forEach(field => {
    createStartupField(field.name, field.value);
  });
}

// ========================================
// COMPONENTS HIERARCHY SYSTEM
// ========================================

let componentIdCounter = 0;

function generateComponentId() {
  return `comp_${Date.now()}_${componentIdCounter++}`;
}

function addMainComponent() {
  const container = document.getElementById('componentsContainer');
  const compId = generateComponentId();
  
  const componentDiv = document.createElement('div');
  componentDiv.className = 'component-block';
  componentDiv.id = compId;
  componentDiv.innerHTML = `
    <div class="component-header">
      <span class="component-title">Main Component ${componentIdCounter}</span>
      <button type="button" class="btn btn-danger btn-sm" onclick="removeComponent('${compId}')">
        Remove Component
      </button>
    </div>
    
    <div class="mb-3">
      <label class="form-label">Component Name</label>
      <input type="text" class="form-control component-name" placeholder="Enter component name" required>
    </div>
    
    <div class="mb-3">
      <label class="form-label">Description/Specifications</label>
      <textarea class="form-control component-description" rows="3" placeholder="Enter component details..." required></textarea>
    </div>
    
    <div class="subcomponents-container" id="subcomp_${compId}"></div>
    
    <button type="button" class="btn btn-sm btn-outline-primary add-subcomponent-btn" onclick="addSubcomponent('${compId}')">
      + Add Subcomponent
    </button>
  `;
  
  container.appendChild(componentDiv);
}

function addSubcomponent(parentId) {
  const container = document.getElementById(`subcomp_${parentId}`);
  const subcompId = generateComponentId();
  
  const subcompDiv = document.createElement('div');
  subcompDiv.className = 'subcomponent-block';
  subcompDiv.id = subcompId;
  subcompDiv.innerHTML = `
    <div class="subcomponent-header">
      <span class="subcomponent-title">Subcomponent</span>
      <button type="button" class="btn btn-danger btn-sm" onclick="removeComponent('${subcompId}')">
        Remove
      </button>
    </div>
    
    <div class="mb-3">
      <label class="form-label">Subcomponent Name</label>
      <input type="text" class="form-control subcomponent-name" placeholder="Enter subcomponent name" required>
    </div>
    
    <div class="mb-3">
      <label class="form-label">Description/Specifications</label>
      <textarea class="form-control subcomponent-description" rows="2" placeholder="Enter details..." required></textarea>
    </div>
    
    <div class="sub-subcomponents-container" id="subsubcomp_${subcompId}"></div>
    
    <button type="button" class="btn btn-sm btn-outline-secondary add-sub-subcomponent-btn" onclick="addSubSubcomponent('${subcompId}')">
      + Add Sub-subcomponent
    </button>
  `;
  
  container.appendChild(subcompDiv);
}

function addSubSubcomponent(parentId) {
  const container = document.getElementById(`subsubcomp_${parentId}`);
  const subsubcompId = generateComponentId();
  
  const subsubcompDiv = document.createElement('div');
  subsubcompDiv.className = 'sub-subcomponent-block';
  subsubcompDiv.id = subsubcompId;
  subsubcompDiv.innerHTML = `
    <div class="sub-subcomponent-header">
      <span class="sub-subcomponent-title">Sub-subcomponent</span>
      <button type="button" class="btn btn-danger btn-sm btn-sm" onclick="removeComponent('${subsubcompId}')">
        Remove
      </button>
    </div>
    
    <div class="mb-2">
      <label class="form-label">Sub-subcomponent Name</label>
      <input type="text" class="form-control sub-subcomponent-name" placeholder="Enter name" required>
    </div>
    
    <div class="mb-2">
      <label class="form-label">Description</label>
      <textarea class="form-control sub-subcomponent-description" rows="2" placeholder="Enter details..." required></textarea>
    </div>
  `;
  
  container.appendChild(subsubcompDiv);
}

function removeComponent(componentId) {
  const element = document.getElementById(componentId);
  if (element && confirm('Are you sure you want to remove this component and all its subcomponents?')) {
    element.remove();
  }
}

document.getElementById('addComponent').addEventListener('click', addMainComponent);

function serializeComponents() {
  const components = [];
  
  document.querySelectorAll('.component-block').forEach(compBlock => {
    const component = {
      name: compBlock.querySelector('.component-name').value,
      description: compBlock.querySelector('.component-description').value,
      subcomponents: []
    };
    
    compBlock.querySelectorAll(':scope > .subcomponents-container > .subcomponent-block').forEach(subcompBlock => {
      const subcomponent = {
        name: subcompBlock.querySelector('.subcomponent-name').value,
        description: subcompBlock.querySelector('.subcomponent-description').value,
        subsubcomponents: []
      };
      
      subcompBlock.querySelectorAll(':scope > .sub-subcomponents-container > .sub-subcomponent-block').forEach(subsubcompBlock => {
        const subsubcomponent = {
          name: subsubcompBlock.querySelector('.sub-subcomponent-name').value,
          description: subsubcompBlock.querySelector('.sub-subcomponent-description').value
        };
        subcomponent.subsubcomponents.push(subsubcomponent);
      });
      
      component.subcomponents.push(subcomponent);
    });
    
    components.push(component);
  });
  
  return components;
}

function loadExistingComponents(componentsData) {
  componentsData.forEach(comp => {
    addMainComponent();
    const compBlock = document.querySelector('.component-block:last-child');
    compBlock.querySelector('.component-name').value = comp.name;
    compBlock.querySelector('.component-description').value = comp.description;
    
    if (comp.subcomponents) {
      comp.subcomponents.forEach(subcomp => {
        const compId = compBlock.id;
        addSubcomponent(compId);
        const subcompBlock = compBlock.querySelector('.subcomponent-block:last-child');
        subcompBlock.querySelector('.subcomponent-name').value = subcomp.name;
        subcompBlock.querySelector('.subcomponent-description').value = subcomp.description;
        
        if (subcomp.subsubcomponents) {
          subcomp.subsubcomponents.forEach(subsubcomp => {
            const subcompId = subcompBlock.id;
            addSubSubcomponent(subcompId);
            const subsubcompBlock = subcompBlock.querySelector('.sub-subcomponent-block:last-child');
            subsubcompBlock.querySelector('.sub-subcomponent-name').value = subsubcomp.name;
            subsubcompBlock.querySelector('.sub-subcomponent-description').value = subsubcomp.description;
          });
        }
      });
    }
  });
}

window.loadExistingComponents = loadExistingComponents;

// ========================================
// FORM SUBMISSION
// ========================================

const form = document.querySelector('form');
const submitBtn = document.getElementById('submitBtn');
const saveDraftBtn = document.getElementById('saveDraftBtn');

form.addEventListener('submit', function(e) {
  formChanged = false;
  
  const customFields = Array.from(document.querySelectorAll('.custom-field-item')).map(item => ({
    name: item.querySelector('.custom-field-name').value,
    value: item.querySelector('.custom-field-value').value
  }));
  
  const clinicalFields = Array.from(document.querySelectorAll('#clinicalFieldsContainer .field-group-item')).map(item => ({
    name: item.querySelector('.clinical-field-name').value,
    value: item.querySelector('.clinical-field-value').value
  }));
  
  const accessoriesFields = Array.from(document.querySelectorAll('#accessoriesFieldsContainer .field-group-item')).map(item => ({
    name: item.querySelector('.accessories-field-name').value,
    value: item.querySelector('.accessories-field-value').value
  }));
  
  const startupFields = Array.from(document.querySelectorAll('#startupFieldsContainer .field-group-item')).map(item => ({
    name: item.querySelector('.startup-field-name').value,
    value: item.querySelector('.startup-field-value').value
  }));
  
  const componentsData = serializeComponents();
  
  // IMPORTANT: Also serialize comparison table data
  const comparisonData = window.serializeComparisonTable ? window.serializeComparisonTable() : null;
  
  const addHiddenInput = (name, value) => {
    let input = form.querySelector(`input[name="${name}"]`);
    if (!input) {
      input = document.createElement('input');
      input.type = 'hidden';
      input.name = name;
      form.appendChild(input);
    }
    input.value = JSON.stringify(value);
  };
  
  addHiddenInput('custom_fields', customFields);
  addHiddenInput('clinical_applications', clinicalFields);
  addHiddenInput('accessories_required', accessoriesFields);
  addHiddenInput('startup_consumables', startupFields);
  addHiddenInput('components_data', componentsData);
  
  // Add comparison table data
  if (comparisonData) {
    addHiddenInput('comparison_table_data', comparisonData);
    console.log('📊 Form Submit - Comparison Data Added:', comparisonData);
  }
});

// Save as draft button
saveDraftBtn.addEventListener('click', function(e) {
  e.preventDefault();
  console.log('💾 Save as Draft clicked');
  formChanged = false;
  
  // Remove any existing draft inputs
  const existingDraftInput = form.querySelector('input[name="is_draft"]');
  if (existingDraftInput) {
    existingDraftInput.remove();
  }
  
  // Add is_draft flag
  const isDraftInput = document.createElement('input');
  isDraftInput.type = 'hidden';
  isDraftInput.name = 'is_draft';
  isDraftInput.value = 'true';
  form.appendChild(isDraftInput);
  
  // IMPORTANT: Serialize comparison table data BEFORE submitting
  const comparisonData = window.serializeComparisonTable ? window.serializeComparisonTable() : null;
  
  if (comparisonData) {
    console.log('📊 Draft Save - Comparison Data:', comparisonData);
    
    let compInput = form.querySelector('input[name="comparison_table_data"]');
    if (!compInput) {
      compInput = document.createElement('input');
      compInput.type = 'hidden';
      compInput.name = 'comparison_table_data';
      form.appendChild(compInput);
    }
    compInput.value = JSON.stringify(comparisonData);
    
    console.log('📊 Draft Save - JSON String:', compInput.value);
  }
  
  console.log('📤 Submitting form...');
  
  // Submit the form
  form.submit();
});

// ========================================
// TRACK FORM CHANGES
// ========================================

form.addEventListener('input', () => {
  formChanged = true;
});

window.addEventListener('beforeunload', (e) => {
  if (formChanged) {
    e.preventDefault();
    e.returnValue = '';
  }
});

// Make functions available globally
window.removeCustomField = removeCustomField;
window.removeClinicalField = removeClinicalField;
window.removeAccessoriesField = removeAccessoriesField;
window.removeStartupField = removeStartupField;
window.removeComponent = removeComponent;
window.addSubcomponent = addSubcomponent;
window.addSubSubcomponent = addSubSubcomponent;