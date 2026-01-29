// ========================================
// UNSAVED CHANGES TRACKING
// ========================================

let formChanged = false;
let pendingNavigation = null;
let isInitialLoad = true;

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
  console.log('💾 User confirmed: Save & Leave');
  
  const modal = bootstrap.Modal.getInstance(document.getElementById('unsavedChangesModal'));
  modal.hide();
  
  // ✅ ALWAYS serialize all fields when saving via modal
  const allDynamicData = serializeAllDynamicFields();
  
  // Populate hidden fields with serialized data
  addHiddenInput('custom_fields', allDynamicData.customFields);
  addHiddenInput('clinical_applications', allDynamicData.clinicalFields);
  addHiddenInput('components_data', allDynamicData.componentsData);
  addHiddenInput('accessories_required', allDynamicData.accessoriesFields);
  addHiddenInput('startup_consumables', allDynamicData.startupFields);
  addHiddenInput('comparison_table_data', allDynamicData.comparisonData);
  
  // Mark as draft
  addHiddenInput('is_draft', 'true');
  
  // Add redirect URL
  addHiddenInput('redirect_to', pendingNavigation || '/list/');
  
  // Mark form as unchanged
  formChanged = false;
  
  // Submit form
  form.submit();
});

// ========================================
// TOGGLE OPTIONAL FIELDS
// ========================================

const toggles = [
  { toggle: 'mdaToggle', block: 'mdaBlock', input: 'mdaInput', defaultText: 'Required; Bidder shall provide a copy of certification' },
  { toggle: 'fdaToggle', block: 'fdaBlock', input: 'fdaInput', defaultText: 'Required; Bidder to provide a copy of certification' },
  { toggle: 'neaToggle', block: 'neaBlock', input: 'neaInput', defaultText: 'Shall comply to required standards' },
  { toggle: 'mohToggle', block: 'mohBlock', input: 'mohInput', defaultText: 'Shall comply to required standards' },
  { toggle: 'authToggle', block: 'authBlock', input: 'authInput', defaultText: 'Authorization (LOA) from the manufacturer. Bidder shall specify the number of years that they have been appointed and the expiry' }
];

toggles.forEach(({ toggle, block, input, defaultText }) => {
  const toggleEl = document.getElementById(toggle);
  const blockEl = document.getElementById(block);
  const inputEl = document.getElementById(input);

  if (toggleEl && blockEl && inputEl) {
    toggleEl.addEventListener('change', function() {
      if (this.checked) {
        blockEl.style.display = 'block';
        inputEl.required = true;
        
        // Only restore default text if field is empty
        if (!inputEl.value || inputEl.value.trim() === '') {
          inputEl.value = defaultText;
        }
      } else {
        blockEl.style.display = 'none';
        inputEl.required = false;
        // DON'T clear the value - it will be preserved
      }
    });
  }
});

// ========================================
// CUSTOM FIELDS (DEVICE INFORMATION)
// ========================================

let customFieldCounter = 0;

function createCustomField(data = null) {
  customFieldCounter++;
  const fieldId = `custom_field_${customFieldCounter}`;
  
  const fieldHtml = `
    <div class="custom-field-item mb-3 p-3 border rounded" id="${fieldId}">
      <div class="d-flex align-items-start">
        <!-- Drag Handle -->
        <div class="drag-handle me-2" style="cursor: move; font-size: 1.5rem; color: #6c757d;">
          ⋮⋮
        </div>
        
        <div class="flex-grow-1">
          <div class="row align-items-start">
            <div class="col-md-5 mb-2">
              <label class="form-label">Field Name</label>
              <input type="text" class="form-control custom-field-name" value="${data?.name || ''}">
            </div>
            <div class="col-md-5 mb-2">
              <label class="form-label">Requirement</label>
              <input type="text" class="form-control custom-field-value" value="${data?.value || ''}">
            </div>
            <div class="col-md-2 mb-2">
              <label class="form-label">Priority</label>
              <select class="form-select priority-selector custom-field-priority">
                <option value="not_specified" ${!data?.priority || data?.priority === 'not_specified' ? 'selected' : ''}>Not Specified</option>
                <option value="preferred" ${data?.priority === 'preferred' ? 'selected' : ''}>Preferred</option>
                <option value="required" ${data?.priority === 'required' ? 'selected' : ''}>Required</option>
              </select>
            </div>
          </div>
          <div class="row">
            <div class="col-12">
              <button type="button" class="btn btn-sm btn-danger" onclick="removeCustomField('${fieldId}')">
                🗑️ Remove
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  `;
  
  customFieldsContainer.insertAdjacentHTML('beforeend', fieldHtml);
  
  // Apply priority color coding
  const newField = document.getElementById(fieldId);
  const prioritySelect = newField.querySelector('.custom-field-priority');
  const valueInput = newField.querySelector('.custom-field-value');
  
  valueInput.setAttribute('data-field-name', `custom_field_${customFieldCounter}`);
  valueInput.classList.add('priority-field');
  
  applyPriorityColor(prioritySelect, valueInput);
  
  prioritySelect.addEventListener('change', function() {
    applyPriorityColor(this, valueInput);
  });
  
  if (!isInitialLoad) {
    formChanged = true;
  }
}

function removeCustomField(fieldId) {
  const field = document.getElementById(fieldId);
  if (field) {
    field.remove();
    formChanged = true;
  }
}

const customFieldsContainer = document.getElementById('customFieldsContainer');
const addCustomFieldBtn = document.getElementById('addCustomField');

addCustomFieldBtn.addEventListener('click', () => createCustomField());

// Load existing custom fields (only if they have content)
if (window.existingCustomFields && window.existingCustomFields.length > 0) {
  window.existingCustomFields.forEach(field => {
    // Only create field if it has actual data
    if (field.name && field.name.trim() !== '') {
      createCustomField(field);
    }
  });
}

// ========================================
// CLINICAL APPLICATIONS FIELDS
// ========================================

let clinicalFieldCounter = 0;
const clinicalFieldsContainer = document.getElementById('clinicalFieldsContainer');
const addClinicalFieldBtn = document.getElementById('addClinicalField');

function createClinicalField(data = null) {
  clinicalFieldCounter++;
  const fieldId = `clinicalField_${clinicalFieldCounter}`;
  
  const fieldDiv = document.createElement('div');
  fieldDiv.className = 'custom-field-item mb-3 p-3 border rounded';
  fieldDiv.id = fieldId;
  fieldDiv.innerHTML = `
    <div class="d-flex align-items-start">
      <!-- Drag Handle -->
      <div class="drag-handle me-2" style="cursor: move; font-size: 1.5rem; color: #6c757d;">
        ⋮⋮
      </div>
      
      <div class="flex-grow-1">
        <div class="row align-items-start">
          <div class="col-md-5 mb-2">
            <label class="form-label">Application/Procedure Name <span class="text-danger">*</span></label>
            <input type="text" class="form-control clinical-field-name" value="${data?.name || ''}" required>
          </div>
          <div class="col-md-5 mb-2">
            <label class="form-label">Requirement</label>
            <textarea class="form-control clinical-field-value" rows="2">${data?.value || ''}</textarea>
          </div>
          <div class="col-md-2 mb-2">
            <label class="form-label">Priority</label>
            <select class="form-select priority-selector clinical-field-priority">
              <option value="not_specified" ${!data?.priority || data?.priority === 'not_specified' ? 'selected' : ''}>Not Specified</option>
              <option value="preferred" ${data?.priority === 'preferred' ? 'selected' : ''}>Preferred</option>
              <option value="required" ${data?.priority === 'required' ? 'selected' : ''}>Required</option>
            </select>
          </div>
        </div>
        <div class="row">
          <div class="col-12">
            <button type="button" class="btn btn-sm btn-danger" onclick="removeClinicalField('${fieldId}')">
              🗑️ Remove
            </button>
          </div>
        </div>
      </div>
    </div>
  `;
  
  clinicalFieldsContainer.appendChild(fieldDiv);
  
  // Apply priority color coding
  const prioritySelect = fieldDiv.querySelector('.clinical-field-priority');
  const valueTextarea = fieldDiv.querySelector('.clinical-field-value');
  
  valueTextarea.setAttribute('data-field-name', `clinical_field_${clinicalFieldCounter}`);
  valueTextarea.classList.add('priority-field');
  
  applyPriorityColor(prioritySelect, valueTextarea);
  
  prioritySelect.addEventListener('change', function() {
    applyPriorityColor(this, valueTextarea);
  });
  
  if (!isInitialLoad) {
  formChanged = true;
}
}

function removeClinicalField(fieldId) {
  const field = document.getElementById(fieldId);
  if (field) {
    field.remove();
    formChanged = true;
  }
}

addClinicalFieldBtn.addEventListener('click', () => createClinicalField());

if (window.existingClinicalFields && window.existingClinicalFields.length > 0) {
  window.existingClinicalFields.forEach(field => createClinicalField(field));
}

// ========================================
// ACCESSORIES REQUIRED FIELDS
// ========================================

let accessoriesFieldCounter = 0;
const accessoriesFieldsContainer = document.getElementById('accessoriesFieldsContainer');
const addAccessoriesFieldBtn = document.getElementById('addAccessoriesField');

function createAccessoriesField(data = null) {
  accessoriesFieldCounter++;
  const fieldId = `accessoriesField_${accessoriesFieldCounter}`;
  
  const fieldDiv = document.createElement('div');
  fieldDiv.className = 'custom-field-item mb-3 p-3 border rounded';
  fieldDiv.id = fieldId;
  fieldDiv.innerHTML = `
    <div class="d-flex align-items-start">
      <!-- Drag Handle -->
      <div class="drag-handle me-2" style="cursor: move; font-size: 1.5rem; color: #6c757d;">
        ⋮⋮
      </div>
      
      <div class="flex-grow-1">
        <div class="row align-items-start">
          <div class="col-md-5 mb-2">
            <label class="form-label">Clinical Application <span class="text-danger">*</span></label>
            <input type="text" class="form-control accessories-field-name" value="${data?.name || ''}" required>
          </div>
          <div class="col-md-5 mb-2">
            <label class="form-label">Requirements</label>
            <textarea class="form-control accessories-field-value" rows="2">${data?.value || ''}</textarea>
          </div>
          <div class="col-md-2 mb-2">
            <label class="form-label">Priority</label>
            <select class="form-select priority-selector accessories-field-priority">
              <option value="not_specified" ${!data?.priority || data?.priority === 'not_specified' ? 'selected' : ''}>Not Specified</option>
              <option value="preferred" ${data?.priority === 'preferred' ? 'selected' : ''}>Preferred</option>
              <option value="required" ${data?.priority === 'required' ? 'selected' : ''}>Required</option>
            </select>
          </div>
        </div>
        <div class="row">
          <div class="col-12">
            <button type="button" class="btn btn-sm btn-danger" onclick="removeAccessoriesField('${fieldId}')">
              🗑️ Remove
            </button>
          </div>
        </div>
      </div>
    </div>
  `;
  
  accessoriesFieldsContainer.appendChild(fieldDiv);
  
  // Apply priority color coding
  const prioritySelect = fieldDiv.querySelector('.accessories-field-priority');
  const valueTextarea = fieldDiv.querySelector('.accessories-field-value');
  
  valueTextarea.setAttribute('data-field-name', `accessories_field_${accessoriesFieldCounter}`);
  valueTextarea.classList.add('priority-field');
  
  applyPriorityColor(prioritySelect, valueTextarea);
  
  prioritySelect.addEventListener('change', function() {
    applyPriorityColor(this, valueTextarea);
  });
  
  if (!isInitialLoad) {
    formChanged = true;
  }
}

function removeAccessoriesField(fieldId) {
  document.getElementById(fieldId).remove();
}

addAccessoriesFieldBtn.addEventListener('click', () => createAccessoriesField());

if (window.existingAccessoriesFields && window.existingAccessoriesFields.length > 0) {
  window.existingAccessoriesFields.forEach(field => {
    createAccessoriesField(field);
  });
}

// ========================================
// START-UP CONSUMABLES FIELDS
// ========================================

let startupFieldCounter = 0;
const startupFieldsContainer = document.getElementById('startupFieldsContainer');
const addStartupFieldBtn = document.getElementById('addStartupField');

function createStartupField(data = null) {
  startupFieldCounter++;
  const fieldId = `startupField_${startupFieldCounter}`;
  
  const fieldDiv = document.createElement('div');
  fieldDiv.className = 'custom-field-item mb-3 p-3 border rounded';
  fieldDiv.id = fieldId;
  fieldDiv.innerHTML = `
    <div class="d-flex align-items-start">
      <!-- Drag Handle -->
      <div class="drag-handle me-2" style="cursor: move; font-size: 1.5rem; color: #6c757d;">
        ⋮⋮
      </div>
      
      <div class="flex-grow-1">
        <div class="row align-items-start">
          <div class="col-md-5 mb-2">
            <label class="form-label">Consumable Name <span class="text-danger">*</span></label>
            <input type="text" class="form-control startup-field-name" value="${data?.name || ''}" required>
          </div>
          <div class="col-md-5 mb-2">
            <label class="form-label">Requirements</label>
            <textarea class="form-control startup-field-value" rows="2">${data?.value || ''}</textarea>
          </div>
          <div class="col-md-2 mb-2">
            <label class="form-label">Priority</label>
            <select class="form-select priority-selector startup-field-priority">
              <option value="not_specified" ${!data?.priority || data?.priority === 'not_specified' ? 'selected' : ''}>Not Specified</option>
              <option value="preferred" ${data?.priority === 'preferred' ? 'selected' : ''}>Preferred</option>
              <option value="required" ${data?.priority === 'required' ? 'selected' : ''}>Required</option>
            </select>
          </div>
        </div>
        <div class="row">
          <div class="col-12">
            <button type="button" class="btn btn-sm btn-danger" onclick="removeStartupField('${fieldId}')">
              🗑️ Remove
            </button>
          </div>
        </div>
      </div>
    </div>
  `;
  
  startupFieldsContainer.appendChild(fieldDiv);
  
  // Apply priority color coding
  const prioritySelect = fieldDiv.querySelector('.startup-field-priority');
  const valueTextarea = fieldDiv.querySelector('.startup-field-value');
  
  valueTextarea.setAttribute('data-field-name', `startup_field_${startupFieldCounter}`);
  valueTextarea.classList.add('priority-field');
  
  applyPriorityColor(prioritySelect, valueTextarea);
  
  prioritySelect.addEventListener('change', function() {
    applyPriorityColor(this, valueTextarea);
  });
  
  if (!isInitialLoad) {
    formChanged = true;
  }
}

function removeStartupField(fieldId) {
  document.getElementById(fieldId).remove();
}

addStartupFieldBtn.addEventListener('click', () => createStartupField());

if (window.existingStartupFields && window.existingStartupFields.length > 0) {
  window.existingStartupFields.forEach(field => {
    createStartupField(field);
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
      <div class="d-flex align-items-center">
        <!-- Drag Handle -->
        <div class="drag-handle me-2" style="cursor: move; font-size: 1.2rem; color: #6c757d;">
          ⋮⋮
        </div>
        <span class="component-title">Main Component ${componentIdCounter}</span>
      </div>
      <button type="button" class="btn btn-danger btn-sm" onclick="removeComponent('${compId}')">
        Remove Component
      </button>
    </div>
    
    <div class="row mb-3">
      <div class="col-md-10">
        <label class="form-label">Component Name</label>
        <input type="text" class="form-control component-name priority-field" data-field-name="comp_name_${compId}" required>
      </div>
      <div class="col-md-2">
        <label class="form-label">Priority</label>
        <select class="form-select priority-selector component-priority">
          <option value="not_specified" selected>Not Specified</option>
          <option value="preferred">Preferred</option>
          <option value="required">Required</option>
        </select>
      </div>
    </div>
    
    <div class="row mb-3">
      <div class="col-md-10">
        <label class="form-label">Requirements</label>
        <textarea class="form-control component-description priority-field" data-field-name="comp_desc_${compId}" rows="3"></textarea>
      </div>
      <div class="col-md-2">
        <label class="form-label">Priority</label>
        <select class="form-select priority-selector component-desc-priority">
          <option value="not_specified" selected>Not Specified</option>
          <option value="preferred">Preferred</option>
          <option value="required">Required</option>
        </select>
      </div>
    </div>
    
    <div class="subcomponents-container" id="subcomp_${compId}"></div>
    
    <button type="button" class="btn btn-sm btn-outline-primary add-subcomponent-btn" onclick="addSubcomponent('${compId}')">
      + Add Subcomponent
    </button>
  `;
  
  container.appendChild(componentDiv);
  
  // Initialize Sortable for this component's subcomponents container
  const subcompContainer = componentDiv.querySelector('.subcomponents-container');
  new Sortable(subcompContainer, {
    animation: 150,
    handle: '.subcomponent-drag-handle',
    ghostClass: 'sortable-ghost',
    group: 'subcomponents',
    onEnd: function(evt) {
      formChanged = true;
      console.log(`📦 Subcomponent moved from ${evt.oldIndex} to ${evt.newIndex}`);
    }
  });
  
  // Apply priority color coding
  const nameInput = componentDiv.querySelector('.component-name');
  const descTextarea = componentDiv.querySelector('.component-description');
  const namePrioritySelect = componentDiv.querySelector('.component-priority');
  const descPrioritySelect = componentDiv.querySelector('.component-desc-priority');
  
  applyPriorityColor(namePrioritySelect, nameInput);
  applyPriorityColor(descPrioritySelect, descTextarea);
  
  namePrioritySelect.addEventListener('change', function() {
    applyPriorityColor(this, nameInput);
  });
  
  descPrioritySelect.addEventListener('change', function() {
    applyPriorityColor(this, descTextarea);
  });
}

function addSubcomponent(parentId) {
  const container = document.getElementById(`subcomp_${parentId}`);
  const subcompId = generateComponentId();
  
  const subcompDiv = document.createElement('div');
  subcompDiv.className = 'subcomponent-block';
  subcompDiv.id = subcompId;
  subcompDiv.innerHTML = `
    <div class="subcomponent-header">
      <div class="d-flex align-items-center">
        <!-- Drag Handle for Subcomponents -->
        <div class="drag-handle subcomponent-drag-handle me-2" style="cursor: move; font-size: 1rem; color: #6c757d;">
          ⋮⋮
        </div>
        <span class="subcomponent-title">Subcomponent</span>
      </div>
      <button type="button" class="btn btn-danger btn-sm" onclick="removeComponent('${subcompId}')">
        Remove
      </button>
    </div>
    
    <div class="row mb-3">
      <div class="col-md-10">
        <label class="form-label">Subcomponent Name</label>
        <input type="text" class="form-control subcomponent-name priority-field" data-field-name="subcomp_name_${subcompId}" required>
      </div>
      <div class="col-md-2">
        <label class="form-label">Priority</label>
        <select class="form-select priority-selector subcomponent-priority">
          <option value="not_specified" selected>Not Specified</option>
          <option value="preferred">Preferred</option>
          <option value="required">Required</option>
        </select>
      </div>
    </div>
    
    <div class="row mb-3">
      <div class="col-md-10">
        <label class="form-label">Requirement</label>
        <textarea class="form-control subcomponent-description priority-field" data-field-name="subcomp_desc_${subcompId}" rows="2" required></textarea>
      </div>
      <div class="col-md-2">
        <label class="form-label">Priority</label>
        <select class="form-select priority-selector subcomponent-desc-priority">
          <option value="not_specified" selected>Not Specified</option>
          <option value="preferred">Preferred</option>
          <option value="required">Required</option>
        </select>
      </div>
    </div>
    
    <div class="sub-subcomponents-container" id="subsubcomp_${subcompId}"></div>
    
    <button type="button" class="btn btn-sm btn-outline-secondary add-sub-subcomponent-btn" onclick="addSubSubcomponent('${subcompId}')">
      + Add Sub-subcomponent
    </button>
  `;
  
  container.appendChild(subcompDiv);
  
  // Initialize Sortable for this subcomponent's sub-subcomponents container
  const subsubcompContainer = subcompDiv.querySelector('.sub-subcomponents-container');
  new Sortable(subsubcompContainer, {
    animation: 150,
    handle: '.subsubcomponent-drag-handle',
    ghostClass: 'sortable-ghost',
    group: 'subsubcomponents',
    onEnd: function(evt) {
      formChanged = true;
      console.log(`📦 Sub-subcomponent moved from ${evt.oldIndex} to ${evt.newIndex}`);
    }
  });
  
  // Apply priority color coding
  const nameInput = subcompDiv.querySelector('.subcomponent-name');
  const descTextarea = subcompDiv.querySelector('.subcomponent-description');
  const namePrioritySelect = subcompDiv.querySelector('.subcomponent-priority');
  const descPrioritySelect = subcompDiv.querySelector('.subcomponent-desc-priority');
  
  applyPriorityColor(namePrioritySelect, nameInput);
  applyPriorityColor(descPrioritySelect, descTextarea);
  
  namePrioritySelect.addEventListener('change', function() {
    applyPriorityColor(this, nameInput);
  });
  
  descPrioritySelect.addEventListener('change', function() {
    applyPriorityColor(this, descTextarea);
  });
}

function addSubSubcomponent(parentId) {
  const container = document.getElementById(`subsubcomp_${parentId}`);
  const subsubcompId = generateComponentId();
  
  const subsubcompDiv = document.createElement('div');
  subsubcompDiv.className = 'sub-subcomponent-block';
  subsubcompDiv.id = subsubcompId;
  subsubcompDiv.innerHTML = `
    <div class="sub-subcomponent-header">
      <div class="d-flex align-items-center">
        <!-- Drag Handle for Sub-subcomponents -->
        <div class="drag-handle subsubcomponent-drag-handle me-2" style="cursor: move; font-size: 0.9rem; color: #6c757d;">
          ⋮⋮
        </div>
        <span class="sub-subcomponent-title">Sub-subcomponent</span>
      </div>
      <button type="button" class="btn btn-danger btn-sm btn-sm" onclick="removeComponent('${subsubcompId}')">
        Remove
      </button>
    </div>
    
    <div class="row mb-2">
      <div class="col-md-10">
        <label class="form-label">Sub-subcomponent Name</label>
        <input type="text" class="form-control sub-subcomponent-name priority-field" data-field-name="subsubcomp_name_${subsubcompId}" required>
      </div>
      <div class="col-md-2">
        <label class="form-label">Priority</label>
        <select class="form-select priority-selector sub-subcomponent-priority">
          <option value="not_specified" selected>Not Specified</option>
          <option value="preferred">Preferred</option>
          <option value="required">Required</option>
        </select>
      </div>
    </div>
    
    <div class="row mb-2">
      <div class="col-md-10">
        <label class="form-label">Requirements</label>
        <textarea class="form-control sub-subcomponent-description priority-field" data-field-name="subsubcomp_desc_${subsubcompId}" rows="2" required></textarea>
      </div>
      <div class="col-md-2">
        <label class="form-label">Priority</label>
        <select class="form-select priority-selector sub-subcomponent-desc-priority">
          <option value="not_specified" selected>Not Specified</option>
          <option value="preferred">Preferred</option>
          <option value="required">Required</option>
        </select>
      </div>
    </div>
  `;
  
  container.appendChild(subsubcompDiv);
  
  // Apply priority color coding
  const nameInput = subsubcompDiv.querySelector('.sub-subcomponent-name');
  const descTextarea = subsubcompDiv.querySelector('.sub-subcomponent-description');
  const namePrioritySelect = subsubcompDiv.querySelector('.sub-subcomponent-priority');
  const descPrioritySelect = subsubcompDiv.querySelector('.sub-subcomponent-desc-priority');
  
  applyPriorityColor(namePrioritySelect, nameInput);
  applyPriorityColor(descPrioritySelect, descTextarea);
  
  namePrioritySelect.addEventListener('change', function() {
    applyPriorityColor(this, nameInput);
  });
  
  descPrioritySelect.addEventListener('change', function() {
    applyPriorityColor(this, descTextarea);
  });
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
      namePriority: compBlock.querySelector('.component-priority')?.value || 'not_specified',
      descriptionPriority: compBlock.querySelector('.component-desc-priority')?.value || 'not_specified',
      subcomponents: []
    };
    
    compBlock.querySelectorAll(':scope > .subcomponents-container > .subcomponent-block').forEach(subcompBlock => {
      const subcomponent = {
        name: subcompBlock.querySelector('.subcomponent-name').value,
        description: subcompBlock.querySelector('.subcomponent-description').value,
        namePriority: subcompBlock.querySelector('.subcomponent-priority')?.value || 'not_specified',
        descriptionPriority: subcompBlock.querySelector('.subcomponent-desc-priority')?.value || 'not_specified',
        subsubcomponents: []
      };
      
      subcompBlock.querySelectorAll(':scope > .sub-subcomponents-container > .sub-subcomponent-block').forEach(subsubcompBlock => {
        const subsubcomponent = {
          name: subsubcompBlock.querySelector('.sub-subcomponent-name').value,
          description: subsubcompBlock.querySelector('.sub-subcomponent-description').value,
          namePriority: subsubcompBlock.querySelector('.sub-subcomponent-priority')?.value || 'not_specified',
          descriptionPriority: subsubcompBlock.querySelector('.sub-subcomponent-desc-priority')?.value || 'not_specified'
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
    
    // Restore main component priorities
    if (comp.namePriority) {
      const namePrioritySelect = compBlock.querySelector('.component-priority');
      namePrioritySelect.value = comp.namePriority;
      applyPriorityColor(namePrioritySelect, compBlock.querySelector('.component-name'));
    }
    if (comp.descriptionPriority) {
      const descPrioritySelect = compBlock.querySelector('.component-desc-priority');
      descPrioritySelect.value = comp.descriptionPriority;
      applyPriorityColor(descPrioritySelect, compBlock.querySelector('.component-description'));
    }
    
    if (comp.subcomponents) {
      comp.subcomponents.forEach(subcomp => {
        const compId = compBlock.id;
        addSubcomponent(compId);
        const subcompBlock = compBlock.querySelector('.subcomponent-block:last-child');
        subcompBlock.querySelector('.subcomponent-name').value = subcomp.name;
        subcompBlock.querySelector('.subcomponent-description').value = subcomp.description;
        
        // Restore subcomponent priorities
        if (subcomp.namePriority) {
          const namePrioritySelect = subcompBlock.querySelector('.subcomponent-priority');
          namePrioritySelect.value = subcomp.namePriority;
          applyPriorityColor(namePrioritySelect, subcompBlock.querySelector('.subcomponent-name'));
        }
        if (subcomp.descriptionPriority) {
          const descPrioritySelect = subcompBlock.querySelector('.subcomponent-desc-priority');
          descPrioritySelect.value = subcomp.descriptionPriority;
          applyPriorityColor(descPrioritySelect, subcompBlock.querySelector('.subcomponent-description'));
        }
        
        if (subcomp.subsubcomponents) {
          subcomp.subsubcomponents.forEach(subsubcomp => {
            const subcompId = subcompBlock.id;
            addSubSubcomponent(subcompId);
            const subsubcompBlock = subcompBlock.querySelector('.sub-subcomponent-block:last-child');
            subsubcompBlock.querySelector('.sub-subcomponent-name').value = subsubcomp.name;
            subsubcompBlock.querySelector('.sub-subcomponent-description').value = subsubcomp.description;
            
            // Restore sub-subcomponent priorities
            if (subsubcomp.namePriority) {
              const namePrioritySelect = subsubcompBlock.querySelector('.sub-subcomponent-priority');
              namePrioritySelect.value = subsubcomp.namePriority;
              applyPriorityColor(namePrioritySelect, subsubcompBlock.querySelector('.sub-subcomponent-name'));
            }
            if (subsubcomp.descriptionPriority) {
              const descPrioritySelect = subsubcompBlock.querySelector('.sub-subcomponent-desc-priority');
              descPrioritySelect.value = subsubcomp.descriptionPriority;
              applyPriorityColor(descPrioritySelect, subsubcompBlock.querySelector('.sub-subcomponent-description'));
            }
          });
        }
      });
    }
  });
}


window.loadExistingComponents = loadExistingComponents;

// Auto-load existing components when editing
if (window.existingComponents && window.existingComponents.length > 0) {
  console.log('📥 Loading existing components:', window.existingComponents);
  loadExistingComponents(window.existingComponents);
}


// ========================================
// FORM SUBMISSION
// ========================================

const form = document.querySelector('form');
const submitBtn = document.getElementById('submitBtn');
const saveDraftBtn = document.getElementById('saveDraftBtn');

// Helper function to add/update hidden inputs
function addHiddenInput(name, value) {
  // Remove existing input if it exists
  const existingInput = form.querySelector(`input[name="${name}"]`);
  if (existingInput) {
    existingInput.remove();
  }
  
  // Create new input
  const input = document.createElement('input');
  input.type = 'hidden';
  input.name = name;
  input.value = typeof value === 'string' ? value : JSON.stringify(value || []);
  form.appendChild(input);
  
  console.log(`✅ Added hidden input: ${name} = ${input.value.substring(0, 100)}...`);
  return input;
}

// Function to serialize all dynamic fields
function serializeAllDynamicFields() {
  console.log('🔍 Starting field serialization...');
  
  const customFields = Array.from(document.querySelectorAll('#customFieldsContainer .custom-field-item')).map(item => ({
    name: item.querySelector('.custom-field-name')?.value || '',
    value: item.querySelector('.custom-field-value')?.value || '',
    priority: item.querySelector('.custom-field-priority')?.value || 'not_specified'
  })).filter(field => field.name && field.name.trim() !== '');
  console.log('📦 Custom fields:', customFields);
  
  const clinicalFields = Array.from(document.querySelectorAll('#clinicalFieldsContainer .custom-field-item')).map(item => ({
    name: item.querySelector('.clinical-field-name')?.value || '',
    value: item.querySelector('.clinical-field-value')?.value || '',
    priority: item.querySelector('.clinical-field-priority')?.value || 'not_specified'
  }));
  console.log('📦 Clinical fields:', clinicalFields);
  
  const accessoriesFields = Array.from(document.querySelectorAll('#accessoriesFieldsContainer .custom-field-item')).map(item => ({
    name: item.querySelector('.accessories-field-name')?.value || '',
    value: item.querySelector('.accessories-field-value')?.value || '',
    priority: item.querySelector('.accessories-field-priority')?.value || 'not_specified'
  }));
  console.log('📦 Accessories fields:', accessoriesFields);
  
  const startupFields = Array.from(document.querySelectorAll('#startupFieldsContainer .custom-field-item')).map(item => ({
    name: item.querySelector('.startup-field-name')?.value || '',
    value: item.querySelector('.startup-field-value')?.value || '',
    priority: item.querySelector('.startup-field-priority')?.value || 'not_specified'
  }));
  console.log('📦 Startup fields:', startupFields);
  
  const componentsData = serializeComponents();
  console.log('📦 Components data:', componentsData);
  
  const comparisonData = window.serializeComparisonTable ? window.serializeComparisonTable() : [];
  console.log('📦 Comparison data:', comparisonData);

  const medicalGasesFields = Array.from(document.querySelectorAll('#medicalGasesFieldsContainer .custom-field-item')).map(item => ({
    name: item.querySelector('.medical-gas-name')?.value || '',
    value: item.querySelector('.medical-gas-value')?.value || '',
    priority: item.querySelector('.medical-gas-priority')?.value || 'not_specified'
  }));
  console.log('📦 Medical Gases fields:', medicalGasesFields);
  
  return {
    customFields,
    clinicalFields,
    accessoriesFields,
    startupFields,
    componentsData,
    comparisonData,
    medicalGasesFields,
  };
}

// On form submit (regular submission)
form.addEventListener('submit', function(e) {
  console.log('📝 Form submit event triggered');
  console.log('🎯 Submit button clicked:', e.submitter?.id);
  
  // Don't prevent default - let form submit normally
  formChanged = false;
  
  const data = serializeAllDynamicFields();
  
  console.log('📤 Adding hidden inputs to form...');
  
  addHiddenInput('custom_fields', data.customFields);
  addHiddenInput('clinical_applications', data.clinicalFields);
  addHiddenInput('accessories_required', data.accessoriesFields);
  addHiddenInput('startup_consumables', data.startupFields);
  addHiddenInput('components_data', data.componentsData);
  addHiddenInput('comparison_table_data', data.comparisonData);
  addHiddenInput('medical_gases', data.medicalGasesFields); 
  
  console.log('✅ All hidden inputs added, form will submit now');
});

// Save as draft button
saveDraftBtn.addEventListener('click', function(e) {
  e.preventDefault();
  e.stopPropagation();
  
  console.log('💾 ==========================================');
  console.log('💾 SAVE AS DRAFT CLICKED');
  console.log('💾 ==========================================');
  
  formChanged = false;
  
  // Log all form data BEFORE serialization
  console.log('📊 Regular form fields:');
  const formData = new FormData(form);
  for (let [key, value] of formData.entries()) {
    console.log(`  ${key}: ${value}`);
  }
  
  // Serialize all dynamic fields
  const data = serializeAllDynamicFields();
  
  console.log('🎯 Adding is_draft flag...');
  addHiddenInput('is_draft', 'true');
  
  console.log('📦 Adding dynamic field data...');
  addHiddenInput('custom_fields', data.customFields);
  addHiddenInput('clinical_applications', data.clinicalFields);
  addHiddenInput('accessories_required', data.accessoriesFields);
  addHiddenInput('startup_consumables', data.startupFields);
  addHiddenInput('components_data', data.componentsData);
  addHiddenInput('comparison_table_data', data.comparisonData);
  addHiddenInput('medical_gases', data.medicalGasesFields); 
  
  console.log('📋 Final FormData before submission:');
  const finalFormData = new FormData(form);
  for (let [key, value] of finalFormData.entries()) {
    if (key.includes('field') || key === 'is_draft') {
      console.log(`  ${key}: ${value.substring(0, 200)}...`);
    } else {
      console.log(`  ${key}: ${value}`);
    }
  }
  
  console.log('🚀 Submitting form in 100ms...');
  
  // Submit the form
  setTimeout(() => {
    console.log('📤 Form.submit() called now!');
    form.submit();
  }, 100);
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

// ========================================
// PRIORITY COLOR CODING
// ========================================

function initializePriorityColorCoding() {
  console.log('🎨 Initializing priority color coding...');
  
  // Find all priority selectors
  document.querySelectorAll('.priority-selector').forEach(selector => {
    const fieldName = selector.name?.replace('priority_', '');
    const targetField = document.querySelector(`.priority-field[data-field-name="${fieldName}"]`);
    
    console.log(`🔍 Found selector for: ${fieldName}`, targetField ? '✅' : '❌');
    
    if (targetField) {
      // Apply initial color based on current selection
      applyPriorityColor(selector, targetField);
      
      // Add change listener
      selector.addEventListener('change', function() {
        console.log(`🎨 Priority changed for ${fieldName}: ${this.value}`);
        applyPriorityColor(this, targetField);
      });
    }
  });
}

function applyPriorityColor(selector, field) {
  const priority = selector.value;
  field.classList.remove('priority-required', 'priority-preferred', 'priority-not_specified');
  field.classList.add(`priority-${priority}`);
  console.log(`✅ Applied color: priority-${priority}`);
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
  console.log('📄 DOM loaded, initializing priority color coding...');
  initializePriorityColorCoding();
});

// ========================================
// SET DEFAULT PRIORITIES FOR NEW SPECS
// ========================================

document.addEventListener('DOMContentLoaded', function() {
  // Check if this is a NEW spec (not editing)
  // For new specs, window.existingComponents won't be defined OR will be empty
  const isNewSpec = typeof window.existingComponents === 'undefined' || 
                    !window.existingComponents || 
                    window.existingComponents.length === 0;

  console.log('🔍 Checking if new spec...');
  console.log('   window.existingComponents:', window.existingComponents);
  console.log('   isNewSpec:', isNewSpec);

  if (isNewSpec) {
    console.log('🎨 Setting default priorities for new spec...');
    
    // Define which fields should have which default priority
    const defaultPriorities = {
      'manufacturer_name': 'not_specified',
      'brand': 'not_specified',
      'model_name': 'not_specified',
      'country_of_manufacture': 'not_specified',
      'year_first_production': 'not_specified',
      'expected_eol': 'required',
      'brochure': 'required',
      'instruction_for_use': 'required',
      'model_picture': 'required',
      'mda_license': 'required',
      'fda_clearance': 'required',
      'nea_standards': 'required',
      'moh_guidelines': 'required',
      'auth_letter': 'required',
      'cleaning_instruction': 'required',
      'product_demo_available': 'required',
      'device_dimension': 'not_specified',
      'device_weight': 'not_specified',
      'device_remarks': 'not_specified'
    };
    
    // Apply default priorities after a short delay (to ensure DOM is ready)
    setTimeout(() => {
      let appliedCount = 0;
      
      Object.keys(defaultPriorities).forEach(fieldName => {
        const selector = document.querySelector(`select[name="priority_${fieldName}"]`);
        const field = document.querySelector(`.priority-field[data-field-name="${fieldName}"]`);
        
        if (selector && field) {
          // Set the dropdown value
          selector.value = defaultPriorities[fieldName];
          
          // Apply the color coding
          applyPriorityColor(selector, field);
          
          appliedCount++;
          console.log(`✅ Set ${fieldName} priority to ${defaultPriorities[fieldName]}`);
        } else {
          console.log(`⚠️ Could not find selector or field for ${fieldName}`);
          if (!selector) console.log(`   Missing selector: select[name="priority_${fieldName}"]`);
          if (!field) console.log(`   Missing field: .priority-field[data-field-name="${fieldName}"]`);
        }
      });
      
      console.log(`✅ Applied ${appliedCount} default priorities!`);
    }, 200); // Slightly longer delay
  } else {
    console.log('📝 Editing existing spec - keeping saved priorities');
  }
});

// ========================================
// IT REQUIREMENTS SECTION TOGGLE
// ========================================

const itRequirementsToggle = document.getElementById('itRequirementsToggle');
const itRequirementsBlock = document.getElementById('itRequirementsBlock');

if (itRequirementsToggle && itRequirementsBlock) {
  itRequirementsToggle.addEventListener('change', function() {
    if (this.checked) {
      itRequirementsBlock.style.display = 'block';
    } else {
      itRequirementsBlock.style.display = 'none';
    }
  });
}

// IT Requirements sub-toggles
const itToggles = [
  { toggle: 'interfaceSystemToggle', block: 'interfaceSystemBlock', input: 'interfaceSystemInput', defaultText: 'Required/ Preferred; e.g: HIS, RIS, EMR, etc' },
  { toggle: 'dicomToggle', block: 'dicomBlock', input: 'dicomInput', defaultText: 'Bidder to specify compatibility e.g DICOM 3.0, PACS Connectivity, DICOM encryption support' },
  { toggle: 'networkingToggle', block: 'networkingBlock', input: 'networkingInput', defaultText: 'Wireless or LAN-Port, or both. Bidder to specify' },
  { toggle: 'middlewareToggle', block: 'middlewareBlock', input: 'middlewareInput', defaultText: 'Bidder to specify' },
  { toggle: 'commProtocolToggle', block: 'commProtocolBlock', input: 'commProtocolInput', defaultText: 'Bidder to specify' },
  { toggle: 'dataPortToggle', block: 'dataPortBlock', input: 'dataPortInput', defaultText: 'Bidder to specify' },
  { toggle: 'upgradeableToggle', block: 'upgradeableBlock', input: 'upgradeableInput', defaultText: 'Software and hardware upgradeable at no cost' },
  { toggle: 'remoteSupportToggle', block: 'remoteSupportBlock', input: 'remoteSupportInput', defaultText: 'Preferred; Off site diagnosis of technical issues and remote fixes' }
];

itToggles.forEach(({ toggle, block, input, defaultText }) => {
  const toggleEl = document.getElementById(toggle);
  const blockEl = document.getElementById(block);
  const inputEl = document.getElementById(input);

  if (toggleEl && blockEl && inputEl) {
    toggleEl.addEventListener('change', function() {
      if (this.checked) {
        blockEl.style.display = 'block';
        inputEl.required = false; // IT fields are optional
        
        if (!inputEl.value || inputEl.value.trim() === '') {
          inputEl.value = defaultText;
        }
      } else {
        blockEl.style.display = 'none';
        inputEl.required = false;
      }
    });
  }
});

// ========================================
// CYBERSECURITY SUBSECTION TOGGLE
// ========================================

const cybersecurityToggle = document.getElementById('cybersecurityToggle');
const cybersecurityBlock = document.getElementById('cybersecurityBlock');

if (cybersecurityToggle && cybersecurityBlock) {
  cybersecurityToggle.addEventListener('change', function() {
    if (this.checked) {
      cybersecurityBlock.style.display = 'block';
    } else {
      cybersecurityBlock.style.display = 'none';
    }
  });
}

// Cybersecurity sub-toggles
const cyberToggles = [
  { toggle: 'softwareVersionToggle', block: 'softwareVersionBlock', input: 'softwareVersionInput', defaultText: 'Bidder to provide' },
  { toggle: 'antivirusToggle', block: 'antivirusBlock', input: 'antivirusInput', defaultText: 'Bidder to specify' },
  { toggle: 'mds2Toggle', block: 'mds2Block', input: 'mds2Input', defaultText: 'Preferred; Bidder to provide Manufacturer Disclosure Statement for Medical Device Security (MDS2) Form' },
  { toggle: 'deactivationToggle', block: 'deactivationBlock', input: 'deactivationInput', defaultText: 'Preferred; Ability to disable (software and hardware)' },
  { toggle: 'securityMeasuresToggle', block: 'securityMeasuresBlock', input: 'securityMeasuresInput', defaultText: 'Bidder to specify if applicable' }
];

cyberToggles.forEach(({ toggle, block, input, defaultText }) => {
  const toggleEl = document.getElementById(toggle);
  const blockEl = document.getElementById(block);
  const inputEl = document.getElementById(input);

  if (toggleEl && blockEl && inputEl) {
    toggleEl.addEventListener('change', function() {
      if (this.checked) {
        blockEl.style.display = 'block';
        inputEl.required = false;
        
        if (!inputEl.value || inputEl.value.trim() === '') {
          inputEl.value = defaultText;
        }
      } else {
        blockEl.style.display = 'none';
        inputEl.required = false;
      }
    });
  }
});

// ========================================
// AUTO-EXPAND IT REQUIREMENTS ON EDIT
// ========================================

// Move this AFTER the toggle listeners are set up
setTimeout(function() {
  console.log('🔍 Checking IT Requirements toggles...');
  
  // Check if any IT requirement sub-toggles are checked
  const hasAnyITFields = 
    document.getElementById('interfaceSystemToggle')?.checked ||
    document.getElementById('dicomToggle')?.checked ||
    document.getElementById('networkingToggle')?.checked ||
    document.getElementById('middlewareToggle')?.checked ||
    document.getElementById('commProtocolToggle')?.checked ||
    document.getElementById('dataPortToggle')?.checked ||
    document.getElementById('upgradeableToggle')?.checked ||
    document.getElementById('remoteSupportToggle')?.checked ||
    document.getElementById('cybersecurityToggle')?.checked;

  console.log('  hasAnyITFields:', hasAnyITFields);

  // If any IT fields are enabled, automatically expand the IT Requirements section
  if (hasAnyITFields) {
    const itToggle = document.getElementById('itRequirementsToggle');
    const itBlock = document.getElementById('itRequirementsBlock');
    
    if (itToggle && itBlock) {
      console.log('✅ Auto-expanding IT Requirements section (sub-fields detected)');
      itToggle.checked = true;
      itBlock.style.display = 'block';
      
      // Also show any checked sub-blocks
      if (document.getElementById('interfaceSystemToggle')?.checked) {
        document.getElementById('interfaceSystemBlock').style.display = 'block';
      }
      if (document.getElementById('dicomToggle')?.checked) {
        document.getElementById('dicomBlock').style.display = 'block';
      }
      if (document.getElementById('networkingToggle')?.checked) {
        document.getElementById('networkingBlock').style.display = 'block';
      }
      if (document.getElementById('middlewareToggle')?.checked) {
        document.getElementById('middlewareBlock').style.display = 'block';
      }
      if (document.getElementById('commProtocolToggle')?.checked) {
        document.getElementById('commProtocolBlock').style.display = 'block';
      }
      if (document.getElementById('dataPortToggle')?.checked) {
        document.getElementById('dataPortBlock').style.display = 'block';
      }
      if (document.getElementById('upgradeableToggle')?.checked) {
        document.getElementById('upgradeableBlock').style.display = 'block';
      }
      if (document.getElementById('remoteSupportToggle')?.checked) {
        document.getElementById('remoteSupportBlock').style.display = 'block';
      }
    }
  }

  // Check if any Cybersecurity sub-toggles are checked
  const hasAnyCyberFields = 
    document.getElementById('softwareVersionToggle')?.checked ||
    document.getElementById('antivirusToggle')?.checked ||
    document.getElementById('mds2Toggle')?.checked ||
    document.getElementById('deactivationToggle')?.checked ||
    document.getElementById('securityMeasuresToggle')?.checked;

  console.log('  hasAnyCyberFields:', hasAnyCyberFields);

  // If any Cybersecurity fields are enabled, automatically expand the Cybersecurity section
  if (hasAnyCyberFields) {
    const cyberToggle = document.getElementById('cybersecurityToggle');
    const cyberBlock = document.getElementById('cybersecurityBlock');
    
    if (cyberToggle && cyberBlock) {
      console.log('✅ Auto-expanding Cybersecurity section (sub-fields detected)');
      cyberToggle.checked = true;
      cyberBlock.style.display = 'block';
      
      // Also expand IT Requirements if Cybersecurity is enabled
      const itToggle = document.getElementById('itRequirementsToggle');
      const itBlock = document.getElementById('itRequirementsBlock');
      if (itToggle && itBlock) {
        itToggle.checked = true;
        itBlock.style.display = 'block';
      }
      
      // Show any checked cyber sub-blocks
      if (document.getElementById('softwareVersionToggle')?.checked) {
        document.getElementById('softwareVersionBlock').style.display = 'block';
      }
      if (document.getElementById('antivirusToggle')?.checked) {
        document.getElementById('antivirusBlock').style.display = 'block';
      }
      if (document.getElementById('mds2Toggle')?.checked) {
        document.getElementById('mds2Block').style.display = 'block';
      }
      if (document.getElementById('deactivationToggle')?.checked) {
        document.getElementById('deactivationBlock').style.display = 'block';
      }
      if (document.getElementById('securityMeasuresToggle')?.checked) {
        document.getElementById('securityMeasuresBlock').style.display = 'block';
      }
    }
  }
}, 300); // Wait 300ms for all toggles to be initialized

// ========================================
// AI CAPABILITIES SECTION TOGGLE
// ========================================

const aiCapabilitiesToggle = document.getElementById('aiCapabilitiesToggle');
const aiCapabilitiesBlock = document.getElementById('aiCapabilitiesBlock');

if (aiCapabilitiesToggle && aiCapabilitiesBlock) {
  aiCapabilitiesToggle.addEventListener('change', function() {
    if (this.checked) {
      aiCapabilitiesBlock.style.display = 'block';
    } else {
      aiCapabilitiesBlock.style.display = 'none';
    }
  });
}

// AI Capabilities sub-toggles
const aiToggles = [
  { toggle: 'aiCapabilityFieldToggle', block: 'aiCapabilityFieldBlock', input: 'aiCapabilityFieldInput', defaultText: 'Bidder to specify AI Capabilities' },
  { toggle: 'aiIntendedUseToggle', block: 'aiIntendedUseBlock', input: 'aiIntendedUseInput', defaultText: 'Bidder to specify' },
  { toggle: 'aiPatientImpactToggle', block: 'aiPatientImpactBlock', input: 'aiPatientImpactInput', defaultText: 'Bidder to specify' },
  { toggle: 'aiRiskClassificationToggle', block: 'aiRiskClassificationBlock', input: 'aiRiskClassificationInput', defaultText: 'Bidder to specify' },
  { toggle: 'aiEmbeddedToggle', block: 'aiEmbeddedBlock', input: 'aiEmbeddedInput', defaultText: 'Bidder to specify' }
];

aiToggles.forEach(({ toggle, block, input, defaultText }) => {
  const toggleEl = document.getElementById(toggle);
  const blockEl = document.getElementById(block);
  const inputEl = document.getElementById(input);

  if (toggleEl && blockEl && inputEl) {
    toggleEl.addEventListener('change', function() {
      if (this.checked) {
        blockEl.style.display = 'block';
        inputEl.required = false; // AI fields are optional
        
        if (!inputEl.value || inputEl.value.trim() === '') {
          inputEl.value = defaultText;
        }
      } else {
        blockEl.style.display = 'none';
        inputEl.required = false;
      }
    });
  }
});

// ========================================
// AUTO-EXPAND AI CAPABILITIES ON EDIT
// ========================================

// Update the auto-expand setTimeout to include AI Capabilities
setTimeout(function() {
  console.log('🔍 Checking AI Capabilities toggles...');
  
  // ...existing IT Requirements checks...
  
  // Check if any AI Capabilities sub-toggles are checked
  const hasAnyAIFields = 
    document.getElementById('aiCapabilityFieldToggle')?.checked ||
    document.getElementById('aiIntendedUseToggle')?.checked ||
    document.getElementById('aiPatientImpactToggle')?.checked ||
    document.getElementById('aiRiskClassificationToggle')?.checked ||
    document.getElementById('aiEmbeddedToggle')?.checked;

  console.log('  hasAnyAIFields:', hasAnyAIFields);

  // If any AI fields are enabled, automatically expand the AI Capabilities section
  if (hasAnyAIFields) {
    const aiToggle = document.getElementById('aiCapabilitiesToggle');
    const aiBlock = document.getElementById('aiCapabilitiesBlock');
    
    if (aiToggle && aiBlock) {
      console.log('✅ Auto-expanding AI Capabilities section (sub-fields detected)');
      aiToggle.checked = true;
      aiBlock.style.display = 'block';
      
      // Also show any checked sub-blocks
      if (document.getElementById('aiCapabilityFieldToggle')?.checked) {
        document.getElementById('aiCapabilityFieldBlock').style.display = 'block';
      }
      if (document.getElementById('aiIntendedUseToggle')?.checked) {
        document.getElementById('aiIntendedUseBlock').style.display = 'block';
      }
      if (document.getElementById('aiPatientImpactToggle')?.checked) {
        document.getElementById('aiPatientImpactBlock').style.display = 'block';
      }
      if (document.getElementById('aiRiskClassificationToggle')?.checked) {
        document.getElementById('aiRiskClassificationBlock').style.display = 'block';
      }
      if (document.getElementById('aiEmbeddedToggle')?.checked) {
        document.getElementById('aiEmbeddedBlock').style.display = 'block';
      }
    }
  }
}, 300); // Wait 300ms for all toggles to be initialized

// ========================================
// MEDICAL GASES OUTLET SECTION
// ========================================

const medicalGasesToggle = document.getElementById('medicalGasesToggle');
const medicalGasesBlock = document.getElementById('medicalGasesBlock');

if (medicalGasesToggle && medicalGasesBlock) {
  medicalGasesToggle.addEventListener('change', function() {
    if (this.checked) {
      medicalGasesBlock.style.display = 'block';
    } else {
      medicalGasesBlock.style.display = 'none';
    }
  });
}

// Medical Gases Dynamic Fields
let medicalGasFieldCounter = 0;
const medicalGasesFieldsContainer = document.getElementById('medicalGasesFieldsContainer');
const addMedicalGasFieldBtn = document.getElementById('addMedicalGasField');

function createMedicalGasField(data = null) {
  medicalGasFieldCounter++;
  const fieldId = `medicalGasField_${medicalGasFieldCounter}`;
  
  const fieldDiv = document.createElement('div');
  fieldDiv.className = 'custom-field-item mb-3 p-3 border rounded';
  fieldDiv.id = fieldId;
  fieldDiv.innerHTML = `
    <div class="d-flex align-items-start">
      <!-- Drag Handle -->
      <div class="drag-handle me-2" style="cursor: move; font-size: 1.5rem; color: #6c757d;">
        ⋮⋮
      </div>
      
      <div class="flex-grow-1">
        <div class="row align-items-start">
          <div class="col-md-5 mb-2">
            <label class="form-label">Gas Type <span class="text-danger">*</span></label>
            <input type="text" class="form-control medical-gas-name" value="${data?.name || ''}" placeholder="e.g., Oxygen, Medical Air, Vacuum" required>
          </div>
          <div class="col-md-5 mb-2">
            <label class="form-label">Requirements</label>
            <textarea class="form-control medical-gas-value" rows="2" placeholder="e.g., Flow rate, pressure requirements, number of outlets">${data?.value || ''}</textarea>
          </div>
          <div class="col-md-2 mb-2">
            <label class="form-label">Priority</label>
            <select class="form-select priority-selector medical-gas-priority">
              <option value="not_specified" ${!data?.priority || data?.priority === 'not_specified' ? 'selected' : ''}>Not Specified</option>
              <option value="preferred" ${data?.priority === 'preferred' ? 'selected' : ''}>Preferred</option>
              <option value="required" ${data?.priority === 'required' ? 'selected' : ''}>Required</option>
            </select>
          </div>
        </div>
        <div class="row">
          <div class="col-12">
            <button type="button" class="btn btn-sm btn-danger" onclick="removeMedicalGasField('${fieldId}')">
              🗑️ Remove
            </button>
          </div>
        </div>
      </div>
    </div>
  `;
  
  medicalGasesFieldsContainer.appendChild(fieldDiv);
  
  // Apply priority color coding
  const prioritySelect = fieldDiv.querySelector('.medical-gas-priority');
  const valueTextarea = fieldDiv.querySelector('.medical-gas-value');
  
  valueTextarea.setAttribute('data-field-name', `medical_gas_${medicalGasFieldCounter}`);
  valueTextarea.classList.add('priority-field');
  
  applyPriorityColor(prioritySelect, valueTextarea);
  
  prioritySelect.addEventListener('change', function() {
    applyPriorityColor(this, valueTextarea);
  });
  
  if (!isInitialLoad) {
    formChanged = true;
  }
}

function removeMedicalGasField(fieldId) {
  const field = document.getElementById(fieldId);
  if (field) {
    field.remove();
    formChanged = true;
  }
}

addMedicalGasFieldBtn.addEventListener('click', () => createMedicalGasField());

// Load existing medical gases fields
if (window.existingMedicalGases && window.existingMedicalGases.length > 0) {
  window.existingMedicalGases.forEach(field => {
    createMedicalGasField(field);
  });
}

// Make function available globally
window.removeMedicalGasField = removeMedicalGasField;

// ========================================
// AUTO-EXPAND MEDICAL GASES ON EDIT
// ========================================

// Update the auto-expand setTimeout to include Medical Gases
setTimeout(function() {
  console.log('🔍 Checking Medical Gases section...');
  
  // Check if any medical gas fields exist
  const hasMedicalGasFields = 
    window.existingMedicalGases && 
    window.existingMedicalGases.length > 0;

  console.log('  hasMedicalGasFields:', hasMedicalGasFields);

  // If any medical gas fields exist, automatically expand the section
  if (hasMedicalGasFields) {
    const gasToggle = document.getElementById('medicalGasesToggle');
    const gasBlock = document.getElementById('medicalGasesBlock');
    
    if (gasToggle && gasBlock) {
      console.log('✅ Auto-expanding Medical Gases section (fields detected)');
      gasToggle.checked = true;
      gasBlock.style.display = 'block';
    }
  }
}, 300);

// ========================================
// DRAG AND DROP FUNCTIONALITY
// ========================================

// Initialize Sortable for Custom Fields
if (customFieldsContainer) {
  new Sortable(customFieldsContainer, {
    animation: 150,
    handle: '.drag-handle',
    ghostClass: 'sortable-ghost',
    chosenClass: 'sortable-chosen',
    dragClass: 'sortable-drag',
    onEnd: function(evt) {
      formChanged = true;
      console.log(`📦 Custom field moved from ${evt.oldIndex} to ${evt.newIndex}`);
    }
  });
}

// Initialize Sortable for Clinical Fields
if (clinicalFieldsContainer) {
  new Sortable(clinicalFieldsContainer, {
    animation: 150,
    handle: '.drag-handle',
    ghostClass: 'sortable-ghost',
    onEnd: function(evt) {
      formChanged = true;
      console.log(`📦 Clinical field moved from ${evt.oldIndex} to ${evt.newIndex}`);
    }
  });
}

// Initialize Sortable for Accessories Fields
if (accessoriesFieldsContainer) {
  new Sortable(accessoriesFieldsContainer, {
    animation: 150,
    handle: '.drag-handle',
    ghostClass: 'sortable-ghost',
    onEnd: function(evt) {
      formChanged = true;
      console.log(`📦 Accessory field moved from ${evt.oldIndex} to ${evt.newIndex}`);
    }
  });
}

// Initialize Sortable for Startup Consumables
if (startupFieldsContainer) {
  new Sortable(startupFieldsContainer, {
    animation: 150,
    handle: '.drag-handle',
    ghostClass: 'sortable-ghost',
    onEnd: function(evt) {
      formChanged = true;
      console.log(`📦 Startup consumable moved from ${evt.oldIndex} to ${evt.newIndex}`);
    }
  });
}

// Initialize Sortable for Medical Gases
if (medicalGasesFieldsContainer) {
  new Sortable(medicalGasesFieldsContainer, {
    animation: 150,
    handle: '.drag-handle',
    ghostClass: 'sortable-ghost',
    onEnd: function(evt) {
      formChanged = true;
      console.log(`📦 Medical gas field moved from ${evt.oldIndex} to ${evt.newIndex}`);
    }
  });
}

// Initialize Sortable for Components (Main Components only)
const componentsContainer = document.getElementById('componentsContainer');
if (componentsContainer) {
  new Sortable(componentsContainer, {
    animation: 150,
    handle: '.component-header',
    ghostClass: 'sortable-ghost',
    onEnd: function(evt) {
      formChanged = true;
      console.log(`📦 Component moved from ${evt.oldIndex} to ${evt.newIndex}`);
    }
  });
}

// ========================================
// ROOM REQUIREMENTS SECTION
// ========================================

const roomRequirementsToggle = document.getElementById('roomRequirementsToggle');
const roomRequirementsBlock = document.getElementById('roomRequirementsBlock');

if (roomRequirementsToggle && roomRequirementsBlock) {
  roomRequirementsToggle.addEventListener('change', function() {
    if (this.checked) {
      roomRequirementsBlock.style.display = 'block';
    } else {
      roomRequirementsBlock.style.display = 'none';
    }
  });
}

// Room Requirements sub-toggles
const roomToggles = [
  { toggle: 'shopDrawingToggle', block: 'shopDrawingBlock', input: 'shopDrawingInput', defaultText: 'Bidder to provide Shop Drawing in AutoCAD and PDF format for the proposed model. Shop Drawing must be in accordance with finalised room drawing attached to the Tender Document. Shop Drawing must clearly indicate installation and room requirement to support successful installation of the equipment in its final location.' },
  { toggle: 'peCertificationToggle', block: 'peCertificationBlock', input: 'peCertificationInput', defaultText: 'To ensure PE Certification is obtained for floor/ceiling loading. Structural drawing for existing beam layout is attached for information' },
  { toggle: 'unistructToggle', block: 'unistructBlock', input: 'unistructInput', defaultText: 'In the event the distance/height from the false ceiling to the concrete beam is more than 1.5m, the Bidder is required to provide additional bracket or unistruct installation at no extra costs to EGH.' },
  { toggle: 'builderWorkToggle', block: 'builderWorkBlock', input: 'builderWorkInput', defaultText: 'To confirm compliance with radiation protection standards' },
  { toggle: 'ceilingHeightToggle', block: 'ceilingHeightBlock', input: 'ceilingHeightInput', defaultText: 'Bidder to specify' },
  { toggle: 'warningLightToggle', block: 'warningLightBlock', input: 'warningLightInput', defaultText: 'White warning light with red diffuser' },
  { toggle: 'avSystemToggle', block: 'avSystemBlock', input: 'avSystemInput', defaultText: 'Bidder to provide 2-ways system. To be integrated with Control Console. Bidder to indicate unit price and include the accessory in the proposed base price.' }
];

roomToggles.forEach(({ toggle, block, input, defaultText }) => {
  const toggleEl = document.getElementById(toggle);
  const blockEl = document.getElementById(block);
  const inputEl = document.getElementById(input);

  if (toggleEl && blockEl && inputEl) {
    toggleEl.addEventListener('change', function() {
      if (this.checked) {
        blockEl.style.display = 'block';
        inputEl.required = false;
        
        if (!inputEl.value || inputEl.value.trim() === '') {
          inputEl.value = defaultText;
        }
      } else {
        blockEl.style.display = 'none';
        inputEl.required = false;
      }
    });
  }
});

// Sub-component toggles for Warning Light
const warningLightSubToggles = [
  { toggle: 'warningLightDimensionsToggle', block: 'warningLightDimensionsBlock', input: 'warningLightDimensionsInput', defaultText: '45 × 45 × 76.4 mm' },
  { toggle: 'lightingLevelToggle', block: 'lightingLevelBlock' },
  { toggle: 'lightInstallationToggle', block: 'lightInstallationBlock' }
];

warningLightSubToggles.forEach(({ toggle, block, input, defaultText }) => {
  const toggleEl = document.getElementById(toggle);
  const blockEl = document.getElementById(block);

  if (toggleEl && blockEl) {
    toggleEl.addEventListener('change', function() {
      if (this.checked) {
        blockEl.style.display = 'block';
        
        if (input && defaultText) {
          const inputEl = document.getElementById(input);
          if (inputEl && (!inputEl.value || inputEl.value.trim() === '')) {
            inputEl.value = defaultText;
          }
        }
      } else {
        blockEl.style.display = 'none';
      }
    });
  }
});

// ========================================
// AUTO-EXPAND ROOM REQUIREMENTS ON EDIT
// ========================================

setTimeout(function() {
  console.log('🔍 Checking Room Requirements section...');
  
  // Check if any room requirement sub-toggles are checked
  const hasAnyRoomFields = 
    document.getElementById('shopDrawingToggle')?.checked ||
    document.getElementById('peCertificationToggle')?.checked ||
    document.getElementById('unistructToggle')?.checked ||
    document.getElementById('builderWorkToggle')?.checked ||
    document.getElementById('ceilingHeightToggle')?.checked ||
    document.getElementById('warningLightToggle')?.checked ||
    document.getElementById('avSystemToggle')?.checked;

  console.log('  hasAnyRoomFields:', hasAnyRoomFields);

  // If any room fields are enabled, automatically expand the section
  if (hasAnyRoomFields) {
    const roomToggle = document.getElementById('roomRequirementsToggle');
    const roomBlock = document.getElementById('roomRequirementsBlock');
    
    if (roomToggle && roomBlock) {
      console.log('✅ Auto-expanding Room Requirements section (sub-fields detected)');
      roomToggle.checked = true;
      roomBlock.style.display = 'block';
      
      // Show any checked sub-blocks
      if (document.getElementById('shopDrawingToggle')?.checked) {
        document.getElementById('shopDrawingBlock').style.display = 'block';
      }
      if (document.getElementById('peCertificationToggle')?.checked) {
        document.getElementById('peCertificationBlock').style.display = 'block';
      }
      if (document.getElementById('unistructToggle')?.checked) {
        document.getElementById('unistructBlock').style.display = 'block';
      }
      if (document.getElementById('builderWorkToggle')?.checked) {
        document.getElementById('builderWorkBlock').style.display = 'block';
      }
      if (document.getElementById('ceilingHeightToggle')?.checked) {
        document.getElementById('ceilingHeightBlock').style.display = 'block';
      }
      if (document.getElementById('warningLightToggle')?.checked) {
        document.getElementById('warningLightBlock').style.display = 'block';
        
        // Also expand warning light sub-components if checked
        if (document.getElementById('warningLightDimensionsToggle')?.checked) {
          document.getElementById('warningLightDimensionsBlock').style.display = 'block';
        }
        if (document.getElementById('lightingLevelToggle')?.checked) {
          document.getElementById('lightingLevelBlock').style.display = 'block';
        }
        if (document.getElementById('lightInstallationToggle')?.checked) {
          document.getElementById('lightInstallationBlock').style.display = 'block';
        }
      }
      if (document.getElementById('avSystemToggle')?.checked) {
        document.getElementById('avSystemBlock').style.display = 'block';
      }
    }
  }
}, 300);

// ========================================
// MEDICAL EQUIPMENT ELECTRICAL REQUIREMENTS SECTION
// ========================================

// Power Plug Toggle
const powerPlugToggle = document.getElementById('powerPlugToggle');
const powerPlugBlock = document.getElementById('powerPlugBlock');
if (powerPlugToggle && powerPlugBlock) {
  powerPlugToggle.addEventListener('change', function() {
    powerPlugBlock.style.display = this.checked ? 'block' : 'none';
  });
}

// Power Cord Toggle
const powerCordToggle = document.getElementById('powerCordToggle');
const powerCordBlock = document.getElementById('powerCordBlock');
if (powerCordToggle && powerCordBlock) {
  powerCordToggle.addEventListener('change', function() {
    powerCordBlock.style.display = this.checked ? 'block' : 'none';
  });
}

// Fuse Holder Toggle
const fuseHolderToggle = document.getElementById('fuseHolderToggle');
const fuseHolderBlock = document.getElementById('fuseHolderBlock');
if (fuseHolderToggle && fuseHolderBlock) {
  fuseHolderToggle.addEventListener('change', function() {
    fuseHolderBlock.style.display = this.checked ? 'block' : 'none';
  });
}

// Transient Protection Toggle
const transientProtectionToggle = document.getElementById('transientProtectionToggle');
const transientProtectionBlock = document.getElementById('transientProtectionBlock');
if (transientProtectionToggle && transientProtectionBlock) {
  transientProtectionToggle.addEventListener('change', function() {
    transientProtectionBlock.style.display = this.checked ? 'block' : 'none';
  });
}

// Circuit Breaker Toggle
const circuitBreakerToggle = document.getElementById('circuitBreakerToggle');
const circuitBreakerBlock = document.getElementById('circuitBreakerBlock');
if (circuitBreakerToggle && circuitBreakerBlock) {
  circuitBreakerToggle.addEventListener('change', function() {
    circuitBreakerBlock.style.display = this.checked ? 'block' : 'none';
  });
}

// Distribution Box Toggle
const distributionBoxToggle = document.getElementById('distributionBoxToggle');
const distributionBoxBlock = document.getElementById('distributionBoxBlock');
if (distributionBoxToggle && distributionBoxBlock) {
  distributionBoxToggle.addEventListener('change', function() {
    distributionBoxBlock.style.display = this.checked ? 'block' : 'none';
  });
}

// Internal Battery Toggle (with sub-components)
const internalBatteryToggle = document.getElementById('internalBatteryToggle');
const internalBatteryBlock = document.getElementById('internalBatteryBlock');
if (internalBatteryToggle && internalBatteryBlock) {
  internalBatteryToggle.addEventListener('change', function() {
    internalBatteryBlock.style.display = this.checked ? 'block' : 'none';
  });
}

// Internal Battery Sub-components
['Type', 'OperatingTime', 'RechargingTime', 'Indicator'].forEach(subcomp => {
  const toggle = document.getElementById(`internalBattery${subcomp}Toggle`);
  const block = document.getElementById(`internalBattery${subcomp}Block`);
  if (toggle && block) {
    toggle.addEventListener('change', function() {
      block.style.display = this.checked ? 'block' : 'none';
    });
  }
});

// External Battery Toggle (with sub-components)
const externalBatteryToggle = document.getElementById('externalBatteryToggle');
const externalBatteryBlock = document.getElementById('externalBatteryBlock');
if (externalBatteryToggle && externalBatteryBlock) {
  externalBatteryToggle.addEventListener('change', function() {
    externalBatteryBlock.style.display = this.checked ? 'block' : 'none';
  });
}

// External Battery Sub-components
['Type', 'OperatingTime', 'RechargingTime', 'Indicator'].forEach(subcomp => {
  const toggle = document.getElementById(`externalBattery${subcomp}Toggle`);
  const block = document.getElementById(`externalBattery${subcomp}Block`);
  if (toggle && block) {
    toggle.addEventListener('change', function() {
      block.style.display = this.checked ? 'block' : 'none';
    });
  }
});

// UPS System Toggle (with sub-components)
const upsSystemToggle = document.getElementById('upsSystemToggle');
const upsSystemBlock = document.getElementById('upsSystemBlock');
if (upsSystemToggle && upsSystemBlock) {
  upsSystemToggle.addEventListener('change', function() {
    upsSystemBlock.style.display = this.checked ? 'block' : 'none';
  });
}

// UPS Sub-components
['Coverage', 'PowerRating', 'Iec62040'].forEach(subcomp => {
  const toggle = document.getElementById(`ups${subcomp}Toggle`);
  const block = document.getElementById(`ups${subcomp}Block`);
  if (toggle && block) {
    toggle.addEventListener('change', function() {
      block.style.display = this.checked ? 'block' : 'none';
    });
  }
});

// Compliance Certificate Toggles
['iec61010', 'isoNsf', 'iec61326', 'iec60601', 'iec60529'].forEach(cert => {
  const toggle = document.getElementById(`${cert}Toggle`);
  const block = document.getElementById(`${cert}Block`);
  if (toggle && block) {
    toggle.addEventListener('change', function() {
      block.style.display = this.checked ? 'block' : 'none';
    });
  }
});

// ========================================
// AUTO-EXPAND ELECTRICAL REQUIREMENTS ON EDIT
// ========================================

setTimeout(function() {
  console.log('🔍 Checking Electrical Requirements toggles...');
  
  // Check if any electrical requirement fields are enabled
  const hasAnyElectricalFields = 
    document.getElementById('powerPlugToggle')?.checked ||
    document.getElementById('powerCordToggle')?.checked ||
    document.getElementById('fuseHolderToggle')?.checked ||
    document.getElementById('transientProtectionToggle')?.checked ||
    document.getElementById('circuitBreakerToggle')?.checked ||
    document.getElementById('distributionBoxToggle')?.checked ||
    document.getElementById('internalBatteryToggle')?.checked ||
    document.getElementById('externalBatteryToggle')?.checked ||
    document.getElementById('upsSystemToggle')?.checked ||
    document.getElementById('iec61010Toggle')?.checked ||
    document.getElementById('isoNsfToggle')?.checked ||
    document.getElementById('iec61326Toggle')?.checked ||
    document.getElementById('iec60601Toggle')?.checked ||
    document.getElementById('iec60529Toggle')?.checked;

  console.log('  hasAnyElectricalFields:', hasAnyElectricalFields);

  if (hasAnyElectricalFields) {
    console.log('✅ Auto-expanding Electrical Requirements section (sub-fields detected)');
    
    // Show all checked blocks
    if (document.getElementById('powerPlugToggle')?.checked) {
      document.getElementById('powerPlugBlock').style.display = 'block';
    }
    if (document.getElementById('powerCordToggle')?.checked) {
      document.getElementById('powerCordBlock').style.display = 'block';
    }
    if (document.getElementById('fuseHolderToggle')?.checked) {
      document.getElementById('fuseHolderBlock').style.display = 'block';
    }
    if (document.getElementById('transientProtectionToggle')?.checked) {
      document.getElementById('transientProtectionBlock').style.display = 'block';
    }
    if (document.getElementById('circuitBreakerToggle')?.checked) {
      document.getElementById('circuitBreakerBlock').style.display = 'block';
    }
    if (document.getElementById('distributionBoxToggle')?.checked) {
      document.getElementById('distributionBoxBlock').style.display = 'block';
    }
    
    // Internal Battery
    if (document.getElementById('internalBatteryToggle')?.checked) {
      document.getElementById('internalBatteryBlock').style.display = 'block';
      ['Type', 'OperatingTime', 'RechargingTime', 'Indicator'].forEach(subcomp => {
        const toggle = document.getElementById(`internalBattery${subcomp}Toggle`);
        const block = document.getElementById(`internalBattery${subcomp}Block`);
        if (toggle?.checked && block) {
          block.style.display = 'block';
        }
      });
    }
    
    // External Battery
    if (document.getElementById('externalBatteryToggle')?.checked) {
      document.getElementById('externalBatteryBlock').style.display = 'block';
      ['Type', 'OperatingTime', 'RechargingTime', 'Indicator'].forEach(subcomp => {
        const toggle = document.getElementById(`externalBattery${subcomp}Toggle`);
        const block = document.getElementById(`externalBattery${subcomp}Block`);
        if (toggle?.checked && block) {
          block.style.display = 'block';
        }
      });
    }
    
    // UPS System
    if (document.getElementById('upsSystemToggle')?.checked) {
      document.getElementById('upsSystemBlock').style.display = 'block';
      ['Coverage', 'PowerRating', 'Iec62040'].forEach(subcomp => {
        const toggle = document.getElementById(`ups${subcomp}Toggle`);
        const block = document.getElementById(`ups${subcomp}Block`);
        if (toggle?.checked && block) {
          block.style.display = 'block';
        }
      });
    }
    
    // Compliance Certificates
    ['iec61010', 'isoNsf', 'iec61326', 'iec60601', 'iec60529'].forEach(cert => {
      const toggle = document.getElementById(`${cert}Toggle`);
      const block = document.getElementById(`${cert}Block`);
      if (toggle?.checked && block) {
        block.style.display = 'block';
      }
    });
  }
}, 300);

// ========================================
// DELIVERY, INSTALLATION & ACCEPTANCE SECTION
// ========================================

// Installation/Site Requirements Toggle
const installationSiteRequirementsToggle = document.getElementById('installationSiteRequirementsToggle');
const installationSiteRequirementsBlock = document.getElementById('installationSiteRequirementsBlock');
if (installationSiteRequirementsToggle && installationSiteRequirementsBlock) {
  installationSiteRequirementsToggle.addEventListener('change', function() {
    installationSiteRequirementsBlock.style.display = this.checked ? 'block' : 'none';
  });
}

// Site Readiness Inspection Toggle
const siteReadinessInspectionToggle = document.getElementById('siteReadinessInspectionToggle');
const siteReadinessInspectionBlock = document.getElementById('siteReadinessInspectionBlock');
if (siteReadinessInspectionToggle && siteReadinessInspectionBlock) {
  siteReadinessInspectionToggle.addEventListener('change', function() {
    siteReadinessInspectionBlock.style.display = this.checked ? 'block' : 'none';
  });
}

// Pre-Installation Commencement Toggle (with sub-components)
const preInstallationCommencementToggle = document.getElementById('preInstallationCommencementToggle');
const preInstallationCommencementBlock = document.getElementById('preInstallationCommencementBlock');
if (preInstallationCommencementToggle && preInstallationCommencementBlock) {
  preInstallationCommencementToggle.addEventListener('change', function() {
    preInstallationCommencementBlock.style.display = this.checked ? 'block' : 'none';
  });
}

// Pre-Installation Sub-components
const floorTrunkingCablingToggle = document.getElementById('floorTrunkingCablingToggle');
const floorTrunkingCablingBlock = document.getElementById('floorTrunkingCablingBlock');
if (floorTrunkingCablingToggle && floorTrunkingCablingBlock) {
  floorTrunkingCablingToggle.addEventListener('change', function() {
    floorTrunkingCablingBlock.style.display = this.checked ? 'block' : 'none';
  });
}

const backfillingScreedinToggle = document.getElementById('backfillingScreedinToggle');
const backfillingScreedinBlock = document.getElementById('backfillingScreedinBlock');
if (backfillingScreedinToggle && backfillingScreedinBlock) {
  backfillingScreedinToggle.addEventListener('change', function() {
    backfillingScreedinBlock.style.display = this.checked ? 'block' : 'none';
  });
}

// Pre-Installation Completion Inspection Toggle
const preInstallationInspectionToggle = document.getElementById('preInstallationInspectionToggle');
const preInstallationInspectionBlock = document.getElementById('preInstallationInspectionBlock');
if (preInstallationInspectionToggle && preInstallationInspectionBlock) {
  preInstallationInspectionToggle.addEventListener('change', function() {
    preInstallationInspectionBlock.style.display = this.checked ? 'block' : 'none';
  });
}

// ========================================
// AUTO-EXPAND DELIVERY & INSTALLATION ON EDIT
// ========================================

setTimeout(function() {
  console.log('🔍 Checking Delivery & Installation toggles...');
  
  // Check if any optional delivery fields are enabled
  const hasAnyDeliveryFields = 
    document.getElementById('installationSiteRequirementsToggle')?.checked ||
    document.getElementById('siteReadinessInspectionToggle')?.checked ||
    document.getElementById('preInstallationCommencementToggle')?.checked ||
    document.getElementById('preInstallationInspectionToggle')?.checked;

  console.log('  hasAnyDeliveryFields:', hasAnyDeliveryFields);

  if (hasAnyDeliveryFields) {
    console.log('✅ Auto-expanding Delivery & Installation optional fields');
    
    // Show all checked blocks
    if (document.getElementById('installationSiteRequirementsToggle')?.checked) {
      document.getElementById('installationSiteRequirementsBlock').style.display = 'block';
    }
    if (document.getElementById('siteReadinessInspectionToggle')?.checked) {
      document.getElementById('siteReadinessInspectionBlock').style.display = 'block';
    }
    if (document.getElementById('preInstallationCommencementToggle')?.checked) {
      document.getElementById('preInstallationCommencementBlock').style.display = 'block';
      
      // Also expand sub-components if checked
      if (document.getElementById('floorTrunkingCablingToggle')?.checked) {
        document.getElementById('floorTrunkingCablingBlock').style.display = 'block';
      }
      if (document.getElementById('backfillingScreedinToggle')?.checked) {
        document.getElementById('backfillingScreedinBlock').style.display = 'block';
      }
    }
    if (document.getElementById('preInstallationInspectionToggle')?.checked) {
      document.getElementById('preInstallationInspectionBlock').style.display = 'block';
    }
  }
}, 300);