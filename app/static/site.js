const alertBox = document.querySelector('[role="alert"]');
if (alertBox) alertBox.focus();

for (const choice of document.querySelectorAll('[data-target]')) {
  const field = document.getElementById(choice.dataset.target);
  field.addEventListener('input', () => {
    choice.setAttribute('aria-pressed', String(field.value === choice.dataset.value));
  });
  choice.addEventListener('click', () => {
    field.value = choice.dataset.value;
    field.dispatchEvent(new Event('input'));
    field.focus();
  });
}

const file = document.querySelector('#csv');
if (file) {
  file.addEventListener('change', () => file.setCustomValidity(''));
  file.addEventListener('invalid', () => {
    if (!file.files.length) file.setCustomValidity('Choose a CSV file or load the sample dataset.');
  });
}

for (const form of document.querySelectorAll('form[data-loading]')) {
  form.addEventListener('submit', event => {
    if (form.hasAttribute('aria-busy')) return event.preventDefault();
    const action = event.submitter?.value;
    const message = {
      reject: 'Exclude this property and all its source rows from export? Unsaved edits will be discarded.',
      split: 'Return each original row to review separately? Unsaved edits will be discarded.'
    }[action];
    if (message && !window.confirm(message)) return event.preventDefault();
    // Keep the submitter enabled so its name and value are posted.
    form.setAttribute('aria-busy', 'true');
    form.querySelector('.busy').textContent = form.dataset.loading;
  });
}
window.addEventListener('pageshow', () => {
  for (const form of document.querySelectorAll('form[aria-busy]')) {
    form.removeAttribute('aria-busy');
    form.querySelector('.busy').textContent = '';
  }
});

// Keep a filtered and paginated queue reachable after opening a property.
const back = document.querySelector('[data-return]');
if (back && document.referrer) {
  const previous = new URL(document.referrer);
  const list = new URL(back.href);
  if (previous.origin === list.origin && previous.pathname === list.pathname &&
      previous.searchParams.get('tab') === list.searchParams.get('tab')) {
    back.href = previous.href;
  }
}
