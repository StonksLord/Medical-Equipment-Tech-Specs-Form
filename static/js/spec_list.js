// ========================================
// SEARCH AND FILTER FUNCTIONALITY
// ========================================

document.addEventListener('DOMContentLoaded', () => {
  const searchInput = document.getElementById('searchInput');
  const filterStatus = document.getElementById('filterStatus');
  const specCards = document.querySelectorAll('.spec-card');

  // Search functionality
  if (searchInput) {
    searchInput.addEventListener('input', filterSpecs);
  }

  // Filter functionality
  if (filterStatus) {
    filterStatus.addEventListener('change', filterSpecs);
  }

  function filterSpecs() {
    const searchTerm = searchInput ? searchInput.value.toLowerCase() : '';
    const statusFilter = filterStatus ? filterStatus.value : 'all';

    specCards.forEach(card => {
      const title = card.querySelector('.spec-title')?.textContent.toLowerCase() || '';
      const umdns = card.querySelector('[data-umdns]')?.textContent.toLowerCase() || '';
      const manufacturer = card.querySelector('[data-manufacturer]')?.textContent.toLowerCase() || '';
      const isDraft = card.querySelector('.draft-badge') !== null;
      const isComplete = card.querySelector('.complete-badge') !== null;

      // Check search match
      const matchesSearch = title.includes(searchTerm) || 
                          umdns.includes(searchTerm) || 
                          manufacturer.includes(searchTerm);

      // Check status filter
      let matchesStatus = true;
      if (statusFilter === 'draft') {
        matchesStatus = isDraft;
      } else if (statusFilter === 'complete') {
        matchesStatus = isComplete;
      }

      // Show/hide card
      if (matchesSearch && matchesStatus) {
        card.style.display = 'block';
      } else {
        card.style.display = 'none';
      }
    });

    // Show empty state if no results
    updateEmptyState();
  }

  function updateEmptyState() {
    const visibleCards = Array.from(specCards).filter(card => card.style.display !== 'none');
    const emptyState = document.getElementById('emptyState');
    const specList = document.getElementById('specList');

    if (emptyState && specList) {
      if (visibleCards.length === 0) {
        emptyState.style.display = 'block';
        emptyState.innerHTML = `
          <div class="empty-state">
            <i class="bi bi-search"></i>
            <h4>No specifications found</h4>
            <p>Try adjusting your search or filter criteria</p>
          </div>
        `;
      } else {
        emptyState.style.display = 'none';
      }
    }
  }

  // Confirm delete
  const deleteButtons = document.querySelectorAll('.btn-delete-spec');
  deleteButtons.forEach(button => {
    button.addEventListener('click', (e) => {
      if (!confirm('Are you sure you want to delete this specification? This action cannot be undone.')) {
        e.preventDefault();
      }
    });
  });
});

// ========================================
// SORT FUNCTIONALITY
// ========================================

function sortSpecs(criteria) {
  const specList = document.getElementById('specList');
  const cards = Array.from(document.querySelectorAll('.spec-card'));

  cards.sort((a, b) => {
    let aValue, bValue;

    switch(criteria) {
      case 'name':
        aValue = a.querySelector('.spec-title').textContent;
        bValue = b.querySelector('.spec-title').textContent;
        return aValue.localeCompare(bValue);
      
      case 'date-newest':
        aValue = new Date(a.querySelector('[data-created]').dataset.created);
        bValue = new Date(b.querySelector('[data-created]').dataset.created);
        return bValue - aValue;
      
      case 'date-oldest':
        aValue = new Date(a.querySelector('[data-created]').dataset.created);
        bValue = new Date(b.querySelector('[data-created]').dataset.created);
        return aValue - bValue;
      
      default:
        return 0;
    }
  });

  // Re-append sorted cards
  cards.forEach(card => specList.appendChild(card));
}