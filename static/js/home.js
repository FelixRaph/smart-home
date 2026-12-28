async function refreshHome() {
  const clock = document.querySelector('#clock');
  const dateLine = document.querySelector('#date-line');

  function updateTime() {
    const now = new Date();
    clock.textContent = now.toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' });
    dateLine.textContent = now.toLocaleDateString([], { weekday: 'long', month: 'long', day: 'numeric' });
  }

  updateTime();
  setInterval(updateTime, 30000);

  try {
    const [weatherResponse, settingsResponse, todosResponse, groceriesResponse] = await Promise.all([
      fetch('/api/weather'),
      fetch('/api/settings'),
      fetch('/api/todos'),
      fetch('/api/groceries'),
    ]);
    if (!weatherResponse.ok || !settingsResponse.ok || !todosResponse.ok || !groceriesResponse.ok) {
      throw new Error('Could not load home data');
    }
    const weather = await weatherResponse.json();
    const settings = await settingsResponse.json();
    const todos = await todosResponse.json();
    const groceries = await groceriesResponse.json();
    const greeting = document.querySelector('#greeting');
    const hour = new Date().getHours();
    const part = hour < 12 ? 'Good morning' : hour < 18 ? 'Good afternoon' : 'Good evening';
    greeting.textContent = settings.name ? `${part}, ${settings.name}` : part;

    const openTodos = todos.todos.filter((todo) => !todo.completed).length;
    const openGroceries = groceries.groceries.filter((grocery) => !grocery.completed).length;
    const temperature = weather.temperature === null ? '—' : `${weather.temperature}°`;
    const high = weather.high === null ? '—' : `${weather.high}°`;
    const low = weather.low === null ? '—' : `${weather.low}°`;
    const rain = weather.rain_chance === null ? '—' : `${weather.rain_chance}%`;
    let readingLine = '';
    if (weather.fetched_at) {
      const fetched = new Date(weather.fetched_at);
      if (!Number.isNaN(fetched.getTime())) {
        readingLine = `<p class="weather-reading-time">${weather.stale ? 'Last reading' : 'Updated'} ${fetched.toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' })}</p>`;
      }
    }
    document.querySelector('#weather-card').innerHTML = `
      <article class="weather-card">
        <div class="weather-top">
          <div><p class="weather-location"></p><div class="temperature"></div></div>
          <div class="weather-icon" aria-hidden="true">☁️</div>
        </div>
        <p class="weather-condition"></p>
        <div class="weather-range"></div>
        <div class="weather-rain"></div>
        ${readingLine}
        <section class="hourly-weather" aria-label="Hourly weather forecast">
          <div class="hourly-weather-title">Next 12 hours</div>
          <div class="hourly-weather-list"></div>
        </section>
      </article>
      <article class="home-list-counts">
        <div><strong>${openTodos}</strong><span>Open to-dos</span></div>
        <div><strong>${openGroceries}</strong><span>Groceries left</span></div>
      </article>`;
    document.querySelector('.weather-location').textContent = weather.location || 'Weather unavailable';
    document.querySelector('.temperature').textContent = temperature;
    document.querySelector('.weather-condition').textContent = weather.condition || 'Weather unavailable';
    document.querySelector('.weather-range').textContent = `High ${high} · Low ${low}`;
    document.querySelector('.weather-rain').textContent = `Rain chance ${rain}`;

    // Hourly forecast
    const hourlyForecast = weather.hourly || [];
    const hourlyContainer = document.querySelector('.hourly-weather-list');
    hourlyContainer.innerHTML = ''; // Clear existing content
    hourlyForecast.forEach((hourData, index) => {
      const temp = hourData.temperature === null ? '—' : `${hourData.temperature}°`;
      const condition = hourData.condition || 'N/A';
      const rainChance = hourData.rain_chance === null ? '—' : `${hourData.rain_chance}%`;
      const icon = hourlyWeatherIcon(hourData.condition);
      const hourMarkup = `
        <div class="hourly-forecast-item">
          <div class="hour">${formatHourlyTime(hourData.time, index)}</div>
          <div class="hourly-temperature">${temp}</div>
          <div class="hourly-condition">${condition}</div>
          <div class="hourly-rain-chance">${rainChance}</div>
          <div class="hourly-icon" aria-hidden="true">${icon}</div>
        </div>`;
      hourlyContainer.insertAdjacentHTML('beforeend', hourMarkup);
    });
  } catch (error) {
    document.querySelector('#weather-card').innerHTML = '<article class="weather-card"><p>Weather unavailable</p></article>';
  }
}

function hourlyWeatherIcon(condition) {
  const value = (condition || '').toLowerCase();
  if (value.includes('thunder')) return '⛈️';
  if (value.includes('snow')) return '🌨️';
  if (value.includes('rain') || value.includes('drizzle') || value.includes('shower')) return '🌦️';
  if (value.includes('fog')) return '🌫️';
  if (value.includes('clear')) return '☀️';
  if (value.includes('cloud') || value.includes('overcast')) return '☁️';
  return '🌡️';
}

function formatHourlyTime(time, index) {
  if (index === 0) return 'Now';
  const clock = time.split('T')[1];
  if (!clock) return time;
  const [hours, minutes] = clock.split(':').map(Number);
  const date = new Date();
  date.setHours(hours, minutes || 0, 0, 0);
  return date.toLocaleTimeString([], { hour: 'numeric' });
}

refreshHome();
