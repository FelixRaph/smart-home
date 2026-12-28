# Smart Home Web App: Requirements v2

## Goal

A private home hub hosted on my Raspberry Pi and used from my iPhone.
Prefer simplicity over complexity. If code already exists, extend it
instead of rewriting it.

## Tech stack

- Python 3, Flask, gunicorn, virtual environment, `requirements.txt`
- Plain HTML, CSS and JavaScript (no framework, no build step)
- JSON files in `data/` using the existing storage module
- Secrets in `.env`; provide `.env.example`
- `data/` and `.env` are ignored by git

## Tabs (bottom bar, no page reload)

1. **Home:** greeting, clock, weather, number of open to-dos and groceries
2. **Lists:** switch between To-do and Groceries
3. **Lights:** placeholder
4. **Music:** Spotify controls
5. **Settings:** name, theme (light/dark/system), weather city

## Lists

- Add, check off, and delete items individually
- Groceries have a name and optional quantity
- Store to-dos in `data/todos.json`, groceries in `data/groceries.json`,
  and settings in `data/settings.json`
- Keep the existing JSON storage format for now; do not migrate to SQLite
- If a grocery JSON file or other equivalent list already exists, import
  it once without duplicates and never delete the source file
- Preserve existing to-do and settings JSON files without rewriting their format

## Weather

- Real data from Open-Meteo (no API key, non-commercial use)
- Default city: Amsterdam, changeable in Settings
- City search uses the Open-Meteo geocoding API; save name,
  coordinates and timezone
- Show current temperature, conditions, today's high/low, rain chance
- A systemd timer fetches every 30 minutes and caches the result in JSON
- Also fetch immediately when the city changes
- If a fetch fails, show the last reading with its time

## Lights (prepare only)

- Own module and tab with sample rooms, on/off and brightness
- Keep device code behind a small interface so a real Philips
  integration (Hue Bridge or WiZ, to be decided) can be added later
- Clearly label it as sample data

## Music (Spotify Web API)

- Use `spotipy` with Authorization Code with PKCE
- Redirect URI: `http://127.0.0.1:8888/callback`
- One-time login script that works on a Pi without a screen
  (I paste the redirected URL back into the terminal)
- Show current track, play/pause, previous, next, volume, device picker
- It controls an existing Spotify device; the app does not play audio
- Handle: not connected, no active device, rate limits, API errors
- Check the current Spotify developer docs before implementing

## Deployment and security

- Listen on `0.0.0.0:5000`, debug off
- systemd service that starts on boot
- Home network only for now (Tailscale later), no port forwarding
- Validate input, show user text safely

## Deliverables

- Working code, tests for the lists API and the migration
- `README.md` with beginner steps, including Spotify setup

## Build order (stop after each step so I can test)

1. JSON storage, lists and migration
2. Weather and city setting
3. Lights placeholder
4. Spotify

## Out of scope

Calendar, local LLM summary, user accounts, real light control
