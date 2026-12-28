# Smart Home Web App: Requirements

## Goal

A simple tabbed web app, hosted on my Raspberry Pi and used from my iPhone. It starts as a frontend with sample data. I will add real backends one at a time. Prefer simplicity over complexity.

## Tech stack

- Backend: Python 3 with Flask, served by gunicorn on the Pi
- Frontend: plain HTML, CSS and JavaScript (no framework, no build step)
- Storage: JSON files in `data/` (ignored by git)
- Python packages in a virtual environment, listed in `requirements.txt`

## Tabs (bottom navigation bar)

1. **Home:** greeting, date, clock and a weather card (sample data)
2. **Lists:** to-do list where I can add, check off and delete items. This one is fully working and saved on the Pi.
3. **Music:** placeholder player with title and play/pause/skip buttons that do nothing yet
4. **Settings:** name used in the greeting, light/dark/system theme

## Design

- Designed for iPhone first, also usable on a laptop
- Respect iOS safe areas so the bottom bar is not hidden by the home indicator
- Large touch targets, system font, light and dark mode
- Switching tabs does not reload the page

## iPhone "app" behaviour

- Web app manifest, `apple-touch-icon` and Apple meta tags
- Opens full screen from "Add to Home Screen"
- No service worker or offline mode for now

## Structure

```
app.py            # creates the app, registers modules
modules/          # one Flask blueprint per feature
templates/index.html
static/           # css, one js file per tab, icons
data/
deploy/           # systemd service file
```

## API

- `GET /api/weather` (sample data)
- `GET /api/todos`, `POST /api/todos`, `PATCH /api/todos/<id>`, `DELETE /api/todos/<id>`
- `GET /api/settings`, `PUT /api/settings`

A new feature should need only a new module, a new JS file and one registration line.

## Deployment

- Runs on Raspberry Pi OS, listening on `0.0.0.0:5000`
- systemd service that starts on boot and restarts after a crash
- Update with `git pull` followed by a service restart
- Remote access through Tailscale later; no router port forwarding

## Security

- No secrets in git: use a `.env` file and provide `.env.example`
- Flask debug mode off on the Pi
- Validate API input and show user text safely (no raw HTML)

## Deliverables

- Working code
- `README.md` with beginner-friendly steps: clone, install, run, enable the service, add to iPhone
- A few basic tests for the to-do API

## Done when

- I can open the app from my iPhone on home Wi-Fi
- To-dos are still there after the Pi reboots
- All four tabs work as described

## Out of scope for now

User accounts, real music playback, real weather, smart device control
