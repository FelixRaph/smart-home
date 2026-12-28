const settingsForm = document.querySelector('#settings-form');
const nameInput = document.querySelector('#name-input');
const settingsStatus = document.querySelector('#settings-status');
const citySearchInput = document.querySelector('#city-search-input');
const citySearchButton = document.querySelector('#city-search-button');
const cityResults = document.querySelector('#city-results');
const selectedCityLabel = document.querySelector('#selected-city');
let selectedCity = null;

function applyTheme(theme) {
  document.body.classList.remove('light', 'dark', 'system');
  document.body.classList.add(theme);
  const isDark = theme === 'dark' || (theme === 'system' && window.matchMedia('(prefers-color-scheme: dark)').matches);
  document.querySelector('meta[name="theme-color"]').setAttribute('content', isDark ? '#111318' : '#f2f4f7');
}

function showSelectedCity(city) {
  selectedCity = city;
  selectedCityLabel.textContent = city ? `Selected: ${city.display_name || city.name}` : '';
}

async function loadSettings() {
  try {
    const response = await fetch('/api/settings');
    if (!response.ok) throw new Error('Could not load settings');
    const settings = await response.json();
    nameInput.value = settings.name;
    const radio = settingsForm.querySelector(`input[name="theme"][value="${settings.theme}"]`);
    if (radio) radio.checked = true;
    showSelectedCity(settings.weather_city);
    applyTheme(settings.theme);
  } catch (error) {
    settingsStatus.textContent = error.message;
  }
}

async function searchCities() {
  const query = citySearchInput.value.trim();
  if (!query) {
    cityResults.textContent = 'Enter a city name';
    return;
  }
  citySearchButton.disabled = true;
  cityResults.textContent = 'Searching…';
  try {
    const response = await fetch('/api/weather/search', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({ query }),
    });
    const body = await response.json();
    if (!response.ok) throw new Error(body.error || 'City search unavailable');
    cityResults.replaceChildren();
    if (!body.cities.length) {
      cityResults.textContent = 'No matching cities found';
      return;
    }
    body.cities.forEach((city) => {
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'city-result';
      button.textContent = city.display_name;
      button.addEventListener('click', () => {
        cityResults.querySelectorAll('.city-result').forEach((item) => item.classList.remove('selected'));
        button.classList.add('selected');
        showSelectedCity(city);
      });
      cityResults.appendChild(button);
    });
  } catch (error) {
    cityResults.textContent = error.message;
  } finally {
    citySearchButton.disabled = false;
  }
}

citySearchButton.addEventListener('click', searchCities);
citySearchInput.addEventListener('keydown', (event) => {
  if (event.key === 'Enter') {
    event.preventDefault();
    searchCities();
  }
});

settingsForm.addEventListener('submit', async (event) => {
  event.preventDefault();
  const data = new FormData(settingsForm);
  const settings = { name: data.get('name').trim(), theme: data.get('theme') };
  if (selectedCity) settings.weather_city = selectedCity;
  try {
    const response = await fetch('/api/settings', { method: 'PUT', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(settings) });
    if (!response.ok) { const body = await response.json(); throw new Error(body.error || 'Could not save'); }
    const saved = await response.json();
    showSelectedCity(saved.weather_city);
    applyTheme(settings.theme);
    settingsStatus.textContent = 'Saved';
  } catch (error) { settingsStatus.textContent = error.message; }
});

window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => {
  const checked = settingsForm.querySelector('input[name="theme"]:checked');
  if (checked) applyTheme(checked.value);
});

loadSettings();
