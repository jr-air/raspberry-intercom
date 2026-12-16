# Hub: Asterisk on Home Assistant

The panels (baresip) register with an Asterisk server running as a Home
Assistant app. Home Assistant starts calls by asking Asterisk over its REST
interface (ARI), so a tap on a dashboard button rings the right panels.

| Extension | Panel |
| --- | --- |
| 200 | Master |
| 201-207 | Kitchen, Living room, Gameroom, Main bedroom, Bedroom 2, Bedroom 3, Office |
| 250 | All-call (every room except the caller and rooms in do not disturb) |
| 299 | Front door |

## Files

| File | Goes to |
| --- | --- |
| [`asterisk/custom/pjsip_custom.conf`](asterisk/custom/pjsip_custom.conf) | The 9 panel extensions |
| [`asterisk/custom/extensions_intercom.conf`](asterisk/custom/extensions_intercom.conf) | The intercom dialplan |
| [`asterisk/custom/ari.conf`](asterisk/custom/ari.conf) | The REST user Home Assistant uses |
| [`../home-assistant/packages/intercom.yaml`](../home-assistant/packages/intercom.yaml) | Scripts behind the dashboard buttons, and the do-not-disturb sync |

All three Asterisk files go in the app's **custom** folder:
`/addon_configs/3e533915_asterisk/asterisk/custom/` (older versions of the app
use `/config/asterisk/custom/`). Open it with the **Studio Code Server** app or
the **Samba share** (`\\<home-assistant-ip>\addon_configs`).

## Steps

1. **Install the Asterisk app.** Settings > Apps > App store > ⋮ > Repositories,
   add `https://github.com/TECH7Fox/asterisk-hass-addons`, install **Asterisk**
   and start it once so it creates its `default` and `custom` folders.

2. **Copy the three files** from `hub/asterisk/custom/` into the app's `custom`
   folder.
   - In `pjsip_custom.conf`, replace each `PASSWORD_2xx` with the SIP password you
     typed into that panel's installer.
   - In `ari.conf`, replace `CHANGE_THIS_ARI_PASSWORD` with a password of your own.
   - Look in `default/pjsip_default.conf` for a `type=transport` with
     `protocol=udp`. If there isn't one, uncomment the `[transport-udp]` lines at
     the top of `pjsip_custom.conf`.

3. **Include the dialplan.** Copy `default/extensions.conf` to `custom/` (if it
   isn't there already) and add this line at the very end:
   ```
   #include extensions_intercom.conf
   ```

4. **Turn on Asterisk's web server for ARI.** Copy `default/http.conf` to
   `custom/` (if it isn't there already) and make sure its `[general]` section has:
   ```
   enabled=yes
   bindaddr=0.0.0.0
   bindport=8088
   ```
   Leave the other lines alone: the app uses this file for its secure web calling.

5. **Restart the Asterisk app.** In its log (or console), `pjsip show endpoints`
   should list 200-207 and 299, and each panel that's switched on as **Avail**.

6. **Home Assistant side.** Add to `secrets.yaml`:
   ```yaml
   asterisk_ari_user: homeassistant
   asterisk_ari_password: <the password from ari.conf>
   ```
   Copy the updated `home-assistant/packages/intercom.yaml` to
   `/config/packages/` and restart Home Assistant.

7. **Update each panel** so it accepts the hub's auto-answer header
   (installer v2.8 adds `sip_autoanswer=yes` to the baresip account):
   ```bash
   cd ~/raspberry-intercom && git pull
   ./scripts/install-room-station.sh --update
   ```

8. **Test.**
   - On a room panel, tap another room: your panel connects first, then the
     other room answers by itself.
   - **Call all** reaches every room except yours and rooms in do not disturb.
   - Turn on a room's do-not-disturb switch and call it: you hear two beeps.
   - **Hang up** ends the call on the panel you pressed it on.
   - Call the master (it rings, since it doesn't auto-answer) and tap **Answer**
     on the master.

## How a call works

1. Tapping **Kitchen** on the Gameroom panel runs `script.intercom_call` with
   `from_extension: 203`, `extension: 201`.
2. Home Assistant asks Asterisk (ARI) to dial `Local/203@intercom-self`. Asterisk
   rings the Gameroom panel with an auto-answer header, so it connects at once.
3. That call then continues into extension 201 of the `[intercom]` dialplan,
   which checks `DND_201` and dials the Kitchen panel. Rooms auto-answer, so the
   two rooms are talking.

Do not disturb: Home Assistant writes `DND_200`...`DND_207` into Asterisk
whenever a switch changes, at start-up and every 5 minutes (so a restart of the
Asterisk app is healed within 5 minutes).

## Troubleshooting

| Symptom | Fix |
| --- | --- |
| Panel not **Avail** in `pjsip show endpoints` | Password mismatch, or the panel's hub address is wrong. `intercom-room-setup --status` on the panel shows its registration. |
| Buttons do nothing; Home Assistant log says connection refused on 8088 | The web server isn't enabled (step 4). Check from the Home Assistant terminal: `curl -u homeassistant:<password> http://127.0.0.1:8088/ari/asterisk/info` should print JSON. If it still fails, the app isn't sharing the host's network: change `127.0.0.1` in `intercom.yaml` to `3e533915-asterisk`. |
| Master status card says **Can't reach Asterisk** | Same causes as the line above: the ARI web server, the secrets, or the 127.0.0.1 address. |
| Master status card says **Call failed: Asterisk said 404 ...** | The endpoint or extension doesn't exist: copy the latest `extensions_intercom.conf` and `pjsip_custom.conf` and restart the Asterisk app. |
| Master shows **In call** but the room never speaks | The room panel isn't registered or isn't powered: the call reaches the master but has nowhere to go. Check `pjsip show endpoints` for the room. |
| 401 Unauthorized | `asterisk_ari_password` in `secrets.yaml` doesn't match `ari.conf`. |
| Your panel rings instead of connecting when you press a button | The panel is on an older installer: run `--update` (step 7). |
| **Answer** on the master doesn't pick up | Answering works by sending the master a second, auto-answered call that takes over the ringing one. If the master's baresip refuses a second call while one is ringing, set the master to auto-answer instead (`intercom-room-setup --reconfigure`, answer Yes). |
| One-way or no audio | Make sure each panel's echo-cancel setup finished (`intercom-room-setup --status`), and that nothing blocks UDP 10000-20000 between the panels and Home Assistant. |
