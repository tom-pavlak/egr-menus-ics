const statusMessage = document.querySelector('[role="status"]');

for (const field of document.querySelectorAll('li input')) {
  const name = field.getAttribute('aria-label');
  const path = field.value.slice(field.value.lastIndexOf('/feeds/'));
  if (location.protocol === 'https:' || location.protocol === 'http:') {
    field.value = new URL('.' + path, location.href).href;
  }
  const button = document.createElement('button');
  button.textContent = 'Copy link';
  button.setAttribute('aria-label', 'Copy ' + name);
  field.before(button);
  field.hidden = true;

  let timer;
  button.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(field.value);
      field.hidden = true;
      statusMessage.textContent = name + ' copied.';
      button.textContent = 'Copied!';
      clearTimeout(timer);
      timer = setTimeout(() => { button.textContent = 'Copy link'; }, 2000);
    } catch {
      field.hidden = false;
      field.focus();
      field.select();
      statusMessage.textContent = 'Copy the selected link manually.';
    }
  });
}
