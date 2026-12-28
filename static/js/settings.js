const settingsForm = document.querySelector('#settings-form');
const nameInput = document.querySelector('#name-input');
const settingsStatus = document.querySelector('#settings-status');

function applyTheme(theme) {
  document.body.classList.remove('light', 'dark', 'system');
  document.body.classList.add(theme);
  const isDark = theme === 'dark' || (theme === 'system' && window.matchMedia('(prefers-color-scheme: dark)').matches);
  document.querySelector('meta[name="theme-color"]').setAttribute('content', isDark ? '#111318' : '#f2f4f7');
}

async function loadSettings() {
  try {
    const response = await fetch('/api/settings');
    if (!response.ok) throw new Error('Could not load settings');
    const settings = await response.json();
    nameInput.value = settings.name;
    const radio = settingsForm.querySelector(`input[name="theme"][value="${settings.theme}"]`);
    if (radio) radio.checked = true;
    applyTheme(settings.theme);
  } catch (error) {
    settingsStatus.textContent = error.message;
  }
}

settingsForm.addEventListener('submit', async (event) => {
  event.preventDefault();
  const data = new FormData(settingsForm);
  const settings = { name: data.get('name').trim(), theme: data.get('theme') };
  try {
    const response = await fetch('/api/settings', { method: 'PUT', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(settings) });
    if (!response.ok) { const body = await response.json(); throw new Error(body.error || 'Could not save'); }
    applyTheme(settings.theme);
    settingsStatus.textContent = 'Saved';
  } catch (error) { settingsStatus.textContent = error.message; }
});

window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => {
  const checked = settingsForm.querySelector('input[name="theme"]:checked');
  if (checked) applyTheme(checked.value);
});

loadSettings();
