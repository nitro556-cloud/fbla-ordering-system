// Flask checks stock and calculates money; these controls enhance the forms.
function setUpQuantityControl(control) {
  const input = control.querySelector('input');
  const buttons = control.querySelectorAll('[data-step]');

  function updateButtons() {
    const quantity = Number(input.value);
    for (const button of buttons) {
      const decreasing = Number(button.dataset.step) < 0;
      const atLimit = decreasing
        ? quantity <= Number(input.min)
        : quantity >= Number(input.max);
      button.disabled = input.disabled || atLimit;
    }
  }

  for (const button of buttons) {
    button.hidden = false;
    button.addEventListener('click', () => {
      if (!input.checkValidity()) {
        input.value = input.min;
      } else if (Number(button.dataset.step) > 0) {
        input.stepUp();
      } else {
        input.stepDown();
      }
      input.dispatchEvent(new Event('input', {bubbles: true}));
      input.dispatchEvent(new Event('change', {bubbles: true}));
    });
  }
  input.addEventListener('input', updateButtons);
  updateButtons();
}

for (const control of document.querySelectorAll('.quantity-control')) {
  setUpQuantityControl(control);
}

const settingsForm = document.querySelector('[data-settings-form]');
if (settingsForm) {
  const status = settingsForm.querySelector('[data-preview-status]');
  const preview = settingsForm.querySelector('.total-preview');
  let timer;
  let pendingRequest;
  let revision = 0;

  async function refreshTotal(currentRevision) {
    const controller = new AbortController();
    pendingRequest = controller;
    preview.setAttribute('aria-busy', 'true');

    try {
      const response = await fetch(settingsForm.dataset.previewUrl, {
        method: 'POST',
        body: new FormData(settingsForm),
        signal: controller.signal,
      });
      if (response.status !== 200 && response.status !== 400) {
        throw new Error('Preview unavailable');
      }
      const result = await response.json();
      if (typeof result.preview_html !== 'string') throw new Error('Invalid preview response');
      if (currentRevision !== revision) return;

      preview.innerHTML = result.preview_html;
      preview.classList.remove('is-stale');
      status.textContent = result.error
        ? 'Check the message below and correct your choices.'
        : 'Total updated for your current choices. Review it before checkout.';
    } catch (error) {
      if (error.name !== 'AbortError' && currentRevision === revision) {
        status.textContent = 'Could not refresh automatically. Select Update total to try again.';
      }
    } finally {
      if (currentRevision === revision) preview.removeAttribute('aria-busy');
    }
  }

  settingsForm.addEventListener('input', () => {
    revision += 1;
    clearTimeout(timer);
    if (pendingRequest) pendingRequest.abort();
    status.textContent = 'Updating your total…';
    preview.classList.add('is-stale');
    preview.setAttribute('aria-busy', 'true');
    const currentRevision = revision;
    timer = setTimeout(() => refreshTotal(currentRevision), 250);
  });

  // The ordinary POST buttons remain available if the preview request fails.
  settingsForm.addEventListener('submit', () => {
    revision += 1;
    clearTimeout(timer);
    if (pendingRequest) pendingRequest.abort();
  });
}
document.querySelectorAll('.cart-quantity-form input[name="quantity"]').forEach(input => {
  input.addEventListener('input', () => {
    const button = input.closest('form').querySelector('button.secondary');
    button.textContent = 'Save quantity';
  });
});
// Native details keeps secondary navigation usable without JavaScript.
const moreNav = document.querySelector('.more-nav');
if (moreNav) {
  document.addEventListener('click', event => {
    if (!moreNav.contains(event.target)) moreNav.open = false;
  });
  moreNav.addEventListener('keydown', event => {
    if (event.key === 'Escape') {
      moreNav.open = false;
      moreNav.querySelector('summary').focus();
    }
  });
}
