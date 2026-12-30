# Home Assistant: room panel dashboard

A dashboard designed for the 7" portrait panels (720 × 1280), one view per room, using only built-in cards. Each room view is a **sections** view, so you can drag and resize cards in the normal dashboard editor, with one full-width section per block. The sections view normally caps a column at 500 px, which leaves empty space on a 720 px screen, so the room views use the **room-panel** theme ([`themes/room-panel.yaml`](themes/room-panel.yaml)) that lets each section fill the panel's width. The theme is set on the room views themselves (`theme: room-panel`), so your other devices and dashboards are unaffected.

| File | What it is |
| --- | --- |
| [`dashboards/room-panels.yaml`](dashboards/room-panels.yaml) | The dashboard (paste into the raw configuration editor): a view for every room (Room 01–05, Gameroom, Backyard) and the Main (master) view |
| [`themes/room-panel.yaml`](themes/room-panel.yaml) | Theme that lets the room views' sections fill the 7" panel's width (layout only; colours and dark mode unchanged) |
| [`packages/intercom.yaml`](packages/intercom.yaml) | Do-not-disturb switches per room and the intercom call scripts the buttons use |

## Layout (top to bottom)

1. **Top row, three columns:** the date in small text, a large clock in the middle, and the weather forecast on the right.
2. **Intercom:** a large button for every other room, the master station and the front door; **Call all rooms** (asks for confirmation) and **Hang up**. A red **do-not-disturb** badge on the heading toggles this room's DND.
3. **Front door:** the Ring doorbell's last recording as a still picture (`camera.front_doorbell_2`); tap for Ring's live view (`camera.front_doorbell_live_view`). A still picture instead of a live stream keeps the Pi's processor (and temperature) low, and doesn't keep the doorbell streaming.
4. **This room:** lights with a brightness slider, fan, blinds, thermostat.
5. **Music:** this room's Music Assistant player, plus two scene buttons.

## Main view (master station, 10.1" landscape)

A **sections** view, so you can change it in the normal dashboard editor: drag
cards, resize them on the card's **Layout** tab, or add new ones, without YAML.
Three sections side by side:

| Intercom | Time, weather, door | Rooms and house |
| --- | --- | --- |
| A full-width **Master do not disturb** switch | Large clock with the full date | A do-not-disturb switch for every room, two per row |
| A large button for each room and the front door, two per row | Daily weather forecast | Temperature, front door lock, garage doors and garage door power (asks first) |
| **Answer**, **Call all** (asks first) and **Hang up** | Ring doorbell: last recording, tap for live view | **Reload panels** (asks first), **Speaker volume** slider and **Mute** |

Every switch is a full tile: tap anywhere on it to toggle. Sizes are set with
`grid_options` (a section is 12 columns wide; one row is about 56 px).

**Finger-sized on the 10.1" screen:** at 100 % zoom the 1920-pixel screen makes
Home Assistant's cards small and leaves empty space. Installer v2.6 zooms the
master's browser to **150 %** (`KIOSK_SCALE=1.5` in `~/.config/intercom-room.conf`),
which gives the page 1280 × 800 to fill. Try `1.25` or `1.75` if you'd like it
smaller or bigger: edit the value, then `intercom-room-setup --update`.

The master doesn't auto-answer by default, so it has an **Answer** button. Like the
other call buttons, it only logs the action until the hub's Asterisk is set up.

**To add or replace it:** open the Raw configuration editor, delete any old Main
view (from `- title: Main` to the end of that view), and paste the Main view from
`room-panels.yaml` (from `- title: Main` to the end of the file) at the very end. Then update
`packages/intercom.yaml` in `/config/packages/` (it adds `intercom_dnd_master` and
`script.intercom_answer`), restart Home Assistant, and replace the entities marked
`# CHANGE`. The master panel opens `https://<your-home-assistant>/room-panels/main`.

The live call status card ("Calling Room 01...", "Room 01 is calling") isn't in this
view; the Browser Mod call pop-ups do the same job. Its card is in git history
(commit 41e514b) if you want it back.

### Master speaker volume

The slider and Mute tile set the volume of the master's own speakers. Installer
v2.17 runs a small volume service on the master (port 8765, protected by a token);
Home Assistant talks to it with `packages/intercom_master_volume.yaml`.

1. On the master, after `git pull` and `intercom-room-setup --update`, get the token:
   `grep VOLUME_TOKEN ~/.config/intercom-room.conf`
2. Add to `secrets.yaml` (use the master's fixed IP address):

   ```yaml
   intercom_master_volume_url: http://192.168.12.200:8765/volume
   intercom_master_volume_auth: "Bearer <the VOLUME_TOKEN value>"
   ```

3. Copy `packages/intercom_master_volume.yaml` to `/config/packages/`, check the
   configuration and restart Home Assistant.
4. Check `number.intercom_master_volume` shows the current volume (the master was
   at 40 %). Moving it changes the master's volume within a second or two; changes
   made on the Pi itself show up within 10 seconds.

The slider sets the system volume (0-100 %). The amp's hardware cap
(`MASTER_AMP_DB`, −12 dB by default) still applies on top, so 100 % on the slider is
the loudest the cap allows. Test from your PC with
`curl -H "Authorization: Bearer <token>" http://192.168.12.200:8765/volume`.
Room stations can have the same service: set `VOLUME_API=yes` in their
`~/.config/intercom-room.conf` and run `--update`.

### Browser Mod extras (pop-ups and reload)

`packages/intercom_browser_mod.yaml` needs Browser Mod (HACS) with every panel
registered under its hostname: `intercom-main` (200), `intercom-room01` (201),
`intercom-room02` (202), `intercom-room03` (203), `intercom-room04` (204),
`intercom-room05` (205), `intercom-gameroom` (206) and `intercom-backyard` (207). Change the list at the top of
the file if yours differ; each entry also names the panel's extension and its
do-not-disturb switch. It adds:

- **Reload panels:** `script.intercom_refresh_panels` (also a button on the Master
  view) reloads every panel's dashboard, e.g. after editing it.
- **Doorbell pop-up:** the front door camera, live, on every panel not in
  do-not-disturb, closing by itself after 30 s. It opens when the Ring doorbell is
  pressed (its `event.front_doorbell_ding` entity; check the name under Settings →
  Devices → your doorbell) or when the door station (extension 299) calls.
- **Call pop-ups:** while a panel is in a call it shows **Talking to Room 01** with
  a **Hang up** button; a panel that rings (auto-answer off) shows **Room 01 is
  calling** with **Answer** and **Hang up**. The pop-up closes when the call ends.
  It uses `sensor.intercom_calls`, added to `packages/intercom.yaml`.
- **Announcements:** `script.intercom_announce` speaks a message on the panels
  with text-to-speech, played by each panel's browser through its Browser Mod
  media player (`media_player.intercom_room01` and so on). It skips panels in
  do-not-disturb (unless `ignore_dnd: true`) and panels in a call, and takes an
  optional list of extensions. Set `tts_engine` in the script to your
  text-to-speech entity (Settings → Voice assistants, or Developer tools → States,
  filter `tts.`). Use it from any automation:

  ```yaml
  - action: script.intercom_announce
    data:
      message: Dinner is ready
      extensions: ["201", "206"]     # optional; leave out for every panel
  ```
- **Hourly time:** an automation announces "It's 3 PM" on the hour from 8 AM to
  9 PM. Change the hours in it, or turn it off under Settings → Automations.

Copy both packages to `/config/packages/`, check the configuration and restart.

### Voice assistant (`packages/intercom_voice.yaml`)

For panels set up with `intercom-room-setup --voice` (wake word on the panel,
Whisper, OpenAI and Piper on Home Assistant). The full set-up is in
[docs/voice-assistant.md](../docs/voice-assistant.md). This package turns a
panel's do-not-disturb into a mute of its voice assistant's wake word. The panel
mutes the wake word itself during intercom calls.

## Set up

1. **Helpers and scripts:** add to `configuration.yaml` (once):

   ```yaml
   homeassistant:
     packages: !include_dir_named packages
   ```

   Copy `packages/intercom.yaml` to `/config/packages/`, then **Developer tools → YAML → Check configuration** and restart.
2. **Room panel theme:** copy `themes/room-panel.yaml` to `/config/themes/` and add (once) to `configuration.yaml`:

   ```yaml
   frontend:
     themes: !include_dir_merge_named themes
   ```

   Restart, or run the action `frontend.reload_themes`.
3. **Dashboard:** Settings → Dashboards → **Add dashboard** → New dashboard from scratch, title "Room panels", URL `room-panels`. Open it → pencil → ⋮ → **Raw configuration editor**, paste `dashboards/room-panels.yaml`, and replace every entity marked `# CHANGE` with yours (or delete cards you don't need).
4. **Room views:** the file has a view for every room: Room 01–05 (`room01`–`room05`), Gameroom (`gameroom`) and Backyard (`backyard`), all with the same layout. Each already has its own extension on every button, its own do-not-disturb badge, and leaves out its own call button. Change only the room tiles marked `# CHANGE` (lights, fan, blinds) to that room's entities, or delete the ones a room doesn't have.
5. **Panel URL:** each panel opens `https://<your-home-assistant>/room-panels/<path>`.
6. **Header and sidebar: install the Kiosk Mode component (required to hide them).** Home Assistant cannot hide its header and sidebar on its own; the `kiosk_mode` block at the top of the dashboard only works once this HACS component is installed. See [Kiosk Mode](#kiosk-mode-hacs) below. Keep the panel user non-admin.
7. **Dark mode:** panels installed with the install script (v1.3+) start Chromium with `--force-dark-mode`, so Home Assistant's default theme, and the room-panel theme, show dark on the panels only. On an older panel run `sed -i 's/--kiosk /--kiosk --force-dark-mode /' ~/kiosk.sh` and `sudo systemctl restart getty@tty1`.

## Kiosk Mode (HACS)

The panels hide Home Assistant's header and sidebar with **Kiosk Mode** by NemesisRE, a HACS frontend component. Without it the `kiosk_mode` lines in the dashboard are ignored and the header and sidebar stay visible.

1. **Install HACS** if you don't have it yet (see the HACS documentation).
2. **Install Kiosk Mode:** HACS → search **Kiosk Mode** (NemesisRE) → **Download**. Reload the browser when HACS asks.
3. **Check it's loaded:** Settings → Dashboards → ⋮ (top right) → **Resources** must list a line ending in `/hacsfiles/kiosk-mode/kiosk-mode.js`. (Turn on **Advanced mode** in your profile if there's no Resources menu.)
4. **Dashboard block:** `kiosk_mode:` sits at the top level of the dashboard's raw configuration, flush with `title:` and `views:`:

   ```yaml
   kiosk_mode:
     hide_header: '[[[ !user_is_admin ]]]'
     hide_sidebar: '[[[ !user_is_admin ]]]'
   ```

   This hides them for non-admin users only, so the panel user must have **Administrator** turned off (Settings → People → Users).
5. **On each panel**, clear the browser cache once and restart the kiosk:

   ```bash
   rm -rf ~/.cache/chromium
   sudo systemctl restart getty@tty1
   ```

**Still showing?** Temporarily add `?kiosk` to the end of the panel's `DASHBOARD_URL` (in `~/.config/intercom-room.conf`, single-quoted) and restart the kiosk. If they disappear, the component works and the panel user is probably an admin or the block is indented under a view. If they still show, the component isn't loaded (step 3) or needs updating in HACS.

## Extensions used

| Station | Extension |
| --- | --- |
| Master | 200 |
| Room 01 (`intercom-room01`) | 201 |
| Room 02 (`intercom-room02`) | 202 |
| Room 03 (`intercom-room03`) | 203 |
| Room 04 (`intercom-room04`) | 204 |
| Room 05 (`intercom-room05`) | 205 |
| Gameroom (`intercom-gameroom`) | 206 |
| Backyard (`intercom-backyard`) | 207 |
| Front door | 299 |

In the installer, type the station name without a space (`Room01`, `Gameroom`, `Backyard`) so the hostname becomes `intercom-room01` and the dashboard address ends in `/room-panels/room01`; give each room view the matching `path`.

Change the room names and numbers to match your house; they must match the extensions set on each panel by the install script.

## Status

The buttons work immediately but the scripts only **log** the request (see Settings → Logbook) until the hub's Asterisk is set up. The hub setup will fill in the scripts so Asterisk connects the two panels; the dashboard itself won't need to change.
