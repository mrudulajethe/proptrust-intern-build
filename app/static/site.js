document.querySelectorAll('[data-target]').forEach(button => {
  button.addEventListener('click', () => {
    const field = document.getElementById(button.dataset.target);
    field.value = button.textContent;
    field.focus();
  });
});
document.querySelectorAll('button[value="reject"], button[value="split"]').forEach(button => {
  button.addEventListener('click', e => {
    if (!confirm(button.textContent + '? Unsaved field edits will be discarded.')) e.preventDefault();
  });
});
