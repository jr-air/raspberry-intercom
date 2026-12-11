# Home Assistant: room panel dashboard

A dashboard designed for the 7" portrait panels (720 × 1280), one view per room, using only built-in cards.

| File | What it is |
| --- | --- |
| [`dashboards/room-panels.yaml`](dashboards/room-panels.yaml) | The dashboard (paste into the raw configuration editor) |
| [`packages/intercom.yaml`](packages/intercom.yaml) | Do-not-disturb switches per room and the intercom call scripts the buttons use |

## Layout (top to bottom)

1. **Clock, date and weather:** readable from across the room.
2. **Intercom:** a large button for every other room, the master station and the front door; **Call all rooms** (asks for confirmation) and **Hang up**. A red **do-not-disturb** badge on the heading toggles this room's DND.
3. **Front door:** doorbell camera as a still image refreshed about every 10 seconds; tap for live video. A still image instead of a live stream keeps the Pi's processor (and temperature) low.
4. **This room:** lights with a brightness slider, fan, blinds, thermostat.
5. **Music:** this room's Music Assistant player, plus two scene buttons.

## Set up

1. **Helpers and scripts:** add to `configuration.yaml` (once):

   ```yaml
   homeassistant:
     packages: !include_dir_named packages
   ```

   Copy `packages/intercom.yaml` to `/config/packages/`, then **Developer tools → YAML → Check configuration** and restart.
2. **Dashboard:** Settings → Dashboards → **Add dashboard** → New dashboard from scratch, title "Room panels", URL `room-panels`. Open it → pencil → ⋮ → **Raw configuration editor**, paste `dashboards/room-panels.yaml`, and replace every entity marked `# CHANGE` with yours (or delete cards you don't need).
3. **One view per room:** copy the Gameroom view for each room and change its `title`, `path`, the `from_extension` number on every call button (that room's own extension), the do-not-disturb helper, and the room's entities. Remove the room's own button from its call list.
4. **Panel URL:** each panel opens `https://<your-home-assistant>/room-panels/<path>`.
5. **Header and sidebar:** install **Kiosk Mode** (NemesisRE) from HACS. The `kiosk_mode` block at the top of the dashboard then hides the header and sidebar for non-admin users, i.e. the panels, while admins still see them. Keep the panel user non-admin.
6. **Dark mode:** panels installed with the install script (v1.3+) start Chromium with `--force-dark-mode`, so Home Assistant's default theme shows dark on the panels only. On an older panel run `sed -i 's/--kiosk /--kiosk --force-dark-mode /' ~/kiosk.sh` and `sudo systemctl restart getty@tty1`.

## Extensions used

| Station | Extension |
| --- | --- |
| Master | 200 |
| Kitchen | 201 |
| Living room | 202 |
| Gameroom | 203 |
| Main bedroom | 204 |
| Bedroom 2 | 205 |
| Bedroom 3 | 206 |
| Office | 207 |
| Front door | 299 |

Change the room names and numbers to match your house; they must match the extensions set on each panel by the install script.

## Status

The buttons work immediately but the scripts only **log** the request (see Settings → Logbook) until the hub's Asterisk is set up. The hub setup will fill in the scripts so Asterisk connects the two panels; the dashboard itself won't need to change.
