// ========================================
// SHARED UI BEHAVIOUR
// Replaces the small pieces of Bootstrap JS the app used to rely on:
// dismissible notices, modal show/hide and the draft toast.
// ========================================

(function () {
  'use strict';

  // --- Dismissible notices (Django messages) ------------------------------

  document.addEventListener('click', function (event) {
    const closer = event.target.closest('[data-dismiss="notice"]');
    if (!closer) return;

    const notice = closer.closest('.notice');
    if (notice) notice.remove();
  });

  // --- Modals -------------------------------------------------------------

  function openModal(id) {
    const modal = document.getElementById(id);
    if (!modal) return;
    modal.hidden = false;

    const focusTarget = modal.querySelector('[data-modal-autofocus], button, a, input');
    if (focusTarget) focusTarget.focus();
  }

  function closeModal(id) {
    const modal = typeof id === 'string' ? document.getElementById(id) : id;
    if (modal) modal.hidden = true;
  }

  // Close via [data-close-modal] buttons or a click on the backdrop itself.
  document.addEventListener('click', function (event) {
    const closer = event.target.closest('[data-close-modal]');
    if (closer) {
      closeModal(closer.closest('.modal'));
      return;
    }

    if (event.target.classList && event.target.classList.contains('modal')) {
      closeModal(event.target);
    }
  });

  document.addEventListener('keydown', function (event) {
    if (event.key !== 'Escape') return;

    document.querySelectorAll('.modal:not([hidden])').forEach(function (modal) {
      closeModal(modal);
    });
  });

  // --- Toast --------------------------------------------------------------

  function showToast(id, timeout) {
    const toast = document.getElementById(id);
    if (!toast) return;

    toast.hidden = false;
    window.setTimeout(function () {
      toast.hidden = true;
    }, timeout || 3000);
  }

  window.openModal = openModal;
  window.closeModal = closeModal;
  window.showToast = showToast;
})();
