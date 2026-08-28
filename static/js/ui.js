// ========================================
// SHARED UI BEHAVIOUR
// Replaces the small pieces of Bootstrap JS the app used to rely on:
// dismissible notices, modal show/hide, the confirm dialog and the draft toast.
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

  const FOCUSABLE = [
    'a[href]',
    'button:not([disabled])',
    'input:not([disabled]):not([type="hidden"])',
    'select:not([disabled])',
    'textarea:not([disabled])',
    '[tabindex]:not([tabindex="-1"])'
  ].join(',');

  // Element that had focus before the topmost modal opened, so it can be
  // handed focus back on close.
  const openerStack = [];

  function focusableIn(modal) {
    return Array.prototype.filter.call(
      modal.querySelectorAll(FOCUSABLE),
      function (el) { return el.offsetParent !== null || el === document.activeElement; }
    );
  }

  function openModal(id) {
    const modal = typeof id === 'string' ? document.getElementById(id) : id;
    if (!modal || !modal.hidden) return;

    openerStack.push({ modal: modal, opener: document.activeElement });
    modal.hidden = false;
    document.body.classList.add('has-modal');

    const preferred = modal.querySelector('[data-modal-autofocus]');
    const target = preferred || focusableIn(modal)[0];
    if (target) target.focus();
  }

  function closeModal(id) {
    const modal = typeof id === 'string' ? document.getElementById(id) : id;
    if (!modal || modal.hidden) return;

    modal.hidden = true;

    for (let i = openerStack.length - 1; i >= 0; i--) {
      if (openerStack[i].modal !== modal) continue;

      const opener = openerStack[i].opener;
      openerStack.splice(i, 1);
      if (opener && typeof opener.focus === 'function' && document.contains(opener)) {
        opener.focus();
      }
      break;
    }

    if (!document.querySelector('.modal:not([hidden])')) {
      document.body.classList.remove('has-modal');
    }
  }

  function topModal() {
    const open = document.querySelectorAll('.modal:not([hidden])');
    return open.length ? open[open.length - 1] : null;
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
    const modal = topModal();
    if (!modal) return;

    if (event.key === 'Escape') {
      closeModal(modal);
      return;
    }

    // Keep Tab inside the dialog. Without this the user tabs straight into
    // the form behind the backdrop.
    if (event.key !== 'Tab') return;

    const items = focusableIn(modal);
    if (!items.length) {
      event.preventDefault();
      return;
    }

    const first = items[0];
    const last = items[items.length - 1];

    if (!modal.contains(document.activeElement)) {
      event.preventDefault();
      first.focus();
      return;
    }

    if (event.shiftKey && document.activeElement === first) {
      event.preventDefault();
      last.focus();
    } else if (!event.shiftKey && document.activeElement === last) {
      event.preventDefault();
      first.focus();
    }
  });

  // --- Confirm dialog -----------------------------------------------------
  // Same shape as window.confirm, but rendered in the app's own styling and
  // resolved through a promise. Falls back to window.confirm if the shared
  // dialog markup is not on the page.

  function confirmAction(options) {
    const opts = options || {};
    const modal = document.getElementById('confirmDialog');

    if (!modal) {
      return Promise.resolve(window.confirm(opts.body || 'Are you sure?'));
    }

    const titleEl = modal.querySelector('[data-confirm-title]');
    const bodyEl = modal.querySelector('[data-confirm-body]');
    const okBtn = modal.querySelector('[data-confirm-ok]');
    const cancelBtn = modal.querySelector('[data-confirm-cancel]');

    titleEl.textContent = opts.title || 'Confirm';
    bodyEl.textContent = opts.body || 'Are you sure?';
    okBtn.textContent = opts.confirmLabel || 'Confirm';
    cancelBtn.textContent = opts.cancelLabel || 'Cancel';
    okBtn.className = 'btn ' + (opts.danger ? 'btn--danger' : 'btn--primary');

    return new Promise(function (resolve) {
      function settle(result) {
        okBtn.removeEventListener('click', onOk);
        cancelBtn.removeEventListener('click', onCancel);
        modal.removeEventListener('modal:dismissed', onCancel);
        closeModal(modal);
        resolve(result);
      }
      function onOk() { settle(true); }
      function onCancel() { settle(false); }

      okBtn.addEventListener('click', onOk);
      cancelBtn.addEventListener('click', onCancel);
      modal.addEventListener('modal:dismissed', onCancel);

      openModal(modal);
    });
  }

  // Escape or a backdrop click on the confirm dialog counts as "cancel".
  const confirmModal = document.getElementById('confirmDialog');
  if (confirmModal) {
    const observer = new MutationObserver(function () {
      if (confirmModal.hidden) {
        confirmModal.dispatchEvent(new CustomEvent('modal:dismissed'));
      }
    });
    observer.observe(confirmModal, { attributes: true, attributeFilter: ['hidden'] });
  }

  // --- Auto-submitting filter controls ------------------------------------
  // A checkbox or select marked [data-auto-submit] submits its form on change,
  // so filters stay in one GET form instead of hand-built location changes
  // that drop the other parameters.

  document.addEventListener('change', function (event) {
    const control = event.target.closest('[data-auto-submit]');
    if (!control || !control.form) return;
    control.form.requestSubmit ? control.form.requestSubmit() : control.form.submit();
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
  window.confirmAction = confirmAction;
})();
