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
    const [weatherResponse, settingsResponse] = await Promise.all([
      fetch('/api/weather'),
      fetch('/api/settings'),
    ]);
    if (!weatherResponse.ok || !settingsResponse.ok) throw new Error('Could not load home data');
    const weather = await weatherResponse.json();
    const settings = await settingsResponse.json();
    const greeting = document.querySelector('#greeting');
    const hour = new Date().getHours();
    const part = hour < 12 ? 'Good morning' : hour < 18 ? 'Good afternoon' : 'Good evening';
    greeting.textContent = settings.name ? `${part}, ${settings.name}` : part;

    document.querySelector('#weather-card').innerHTML = `
      <article class="weather-card">
        <div class="weather-top">
          <div><p class="weather-location">${weather.location}</p><div class="temperature">${weather.temperature}°</div></div>
          <div class="weather-icon" aria-hidden="true">☁️</div>
        </div>
        <p class="weather-condition">${weather.condition}</p>
        <div class="weather-range">High ${weather.high}° · Low ${weather.low}°</div>
      </article>`;
  } catch (error) {
    document.querySelector('#weather-card').innerHTML = '<article class="weather-card"><p>Weather unavailable</p></article>';
  }
}

refreshHome();
