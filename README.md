# Smart Home

A simple iPhone-friendly smart home dashboard built with Flask and plain HTML, CSS and JavaScript.

## Features

- Home greeting, live date and clock, real Open-Meteo weather
- Saved to-do list
- Placeholder music player
- Light, dark and system theme settings

## Run on a Raspberry Pi

1. Clone the repository:

   ```bash
   cd ~
   git clone https://github.com/FelixRaph/smart-home.git
   cd smart-home
   ```

2. Create a virtual environment and install dependencies:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   python3 -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

3. Create local configuration:

   ```bash
   cp .env.example .env
   ```

4. Start the app:

   ```bash
   python3 app.py
   ```

   Open `http://<raspberry-pi-ip>:5000` in a browser. Find the Pi address with `hostname -I`.

## Run automatically with systemd

From the project directory:

```bash
sudo cp deploy/smart-home.service /etc/systemd/system/smart-home.service
sudo systemctl daemon-reload
sudo systemctl enable --now smart-home
sudo systemctl status smart-home
```

The service starts on boot and restarts after a crash. The app listens on port `5000` on all network interfaces.

To update:

```bash
cd ~/smart-home
git pull
sudo systemctl restart smart-home
```

## Weather refresh timer

On the Raspberry Pi, install the 10-minute weather refresh timer:

```bash
sudo cp deploy/smart-home-weather.service deploy/smart-home-weather.timer /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now smart-home-weather.timer
sudo systemctl status smart-home-weather.timer
```

The timer fetches Open-Meteo weather every 10 minutes and stores the latest reading in `data/weather.json`. Changing the city in Settings fetches it immediately. If fetching fails, the Home tab displays the last cached reading with its update time.

## Add to an iPhone Home Screen

1. Connect the iPhone to the same Wi-Fi network as the Raspberry Pi.
2. Open `http://<raspberry-pi-ip>:5000` in Safari.
3. Tap **Share**, then **Add to Home Screen**.
4. Open the Smart Home icon to launch in full-screen mode.

Remote access through Tailscale can be configured later without opening router ports.

## Data

To-dos and settings are stored in `data/todos.json` and `data/settings.json`; weather is cached in `data/weather.json`. These files are ignored by Git. Rebooting the Pi preserves them while the app and data directory remain on disk.

## Tests

```bash
source .venv/bin/activate
pytest -q
```

## Development

```bash
source .venv/bin/activate
python3 app.py
```

Flask debug mode is disabled. Gunicorn is used when running as the systemd service.
