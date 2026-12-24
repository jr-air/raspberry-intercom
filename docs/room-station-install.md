# Room Intercom Station: Raspberry Pi 5 Software Install

> **Shortcut:** [`scripts/install-room-station.sh`](../scripts/install-room-station.sh) runs Steps 2–7 automatically and asks for the room name, hostname and SIP extension. It also sets up the **master station**: see [Installing the master station](#installing-the-master-station) at the end. This page explains what it does and how to do each step by hand.

## Overview

Each room station is a Raspberry Pi 5 (4GB) behind a 7" Touch Display 2 that runs four things: a full-screen Home Assistant dashboard, echo-cancelled audio, a SIP intercom client, and basic hardening. Build one station completely, test it, then clone its SD card for the other six rooms.

| Layer | Software | Job |
| --- | --- | --- |
| OS | Raspberry Pi OS Lite (64-bit) | Minimal base with no desktop |
| Screen | cage + Chromium (kiosk) | Shows the room's Home Assistant dashboard full-screen |
| Audio | PipeWire + WebRTC echo cancellation | Hands-free talking without feedback |
| Intercom | baresip (SIP client) | Registers to Asterisk on the hub; makes and answers calls |

**Before you start, have ready:**

- The hub running Home Assistant and Asterisk, with one SIP extension and password per room.
- A 32GB high-endurance microSD card and a computer with Raspberry Pi Imager.
- The station assembled: Pi 5 mounted on the display, DSI ribbon and 5V/GND leads connected, MAX98357A amp and INMP441 mic wired (Step 3).

**Per-room values used below** (change to suit your house):

| Room | Hostname | SIP extension |
| --- | --- | --- |
| Master | intercom-master | 200 |
| Room 1 | intercom-room1 | 201 |
| Room 2–7 | intercom-room2 … intercom-room7 | 202–207 |
| Door | intercom-door | 299 |

Commands assume the user `pi` and the hub at `hub.local`; replace both with yours.

## Step 1: Install the operating system

Flash Raspberry Pi OS Lite (64-bit) with Raspberry Pi Imager, letting Imager preset the hostname, user, Wi-Fi and SSH so the station boots ready for remote setup.

1. In Raspberry Pi Imager choose **Raspberry Pi 5**, then **Raspberry Pi OS (other) → Raspberry Pi OS Lite (64-bit)**, then your microSD card.
2. Open **Edit settings** (OS customisation) and set:
   - Hostname: `intercom-room1`
   - Username `pi` and a strong password
   - Wi-Fi network, password and country `US`
   - Time zone `America/Los_Angeles`
   - Services: enable SSH, ideally with your public key only
3. Write the card, put it in the Pi and power the station from the 24V line. First boot takes a minute or two.
4. Connect from your computer and update everything:

```bash
ssh pi@intercom-room1.local
sudo apt update && sudo apt full-upgrade -y
sudo reboot
```

5. In your router, give each station a fixed (DHCP-reserved) IP address so the hub can always find it.

**Power from the buck converter.** Feed the Pi through a short USB-C power pigtail (20 AWG, 15–20 cm, VBUS and GND only) rather than the GPIO 5V pins: the USB-C input has the Pi's protection, and the Pi unplugs without rewiring. Before connecting, set the converter to 5.1–5.2V and check it at the Pi end under load.

6. Tell the Pi it has a full 5A supply. A plain 5V feed can't report its capacity, so the Pi 5 assumes 3A, shows low-power warnings and limits USB to 600 mA. Add `PSU_MAX_CURRENT=5000` to the bootloader config, then reboot:

```bash
sudo rpi-eeprom-config --edit     # add the line: PSU_MAX_CURRENT=5000
sudo reboot
rpi-eeprom-config | grep PSU      # confirm after reboot
```

> **Warning:** only set `PSU_MAX_CURRENT=5000` when the station's 5V comes from a converter genuinely rated for 5A or more. With a weaker supply the Pi will try to draw more than it can deliver, which can cause brown-outs, SD card corruption or an overheating converter. If you're unsure, skip this step: the station still works, with harmless low-power warnings. The install script asks about this and only sets it if you confirm (change it later with `intercom-room-setup --psu`).

To use the install script instead of Steps 2–7:

```bash
scp scripts/install-room-station.sh pi@intercom-room1.local:
ssh pi@intercom-room1.local
chmod +x install-room-station.sh && ./install-room-station.sh
```

## Step 2: Enable the Touch Display 2

The 7" Touch Display 2 needs one overlay line in `config.txt`; it is natively portrait (720 × 1280), which matches the faceplate, so no rotation is needed.

1. Edit the boot config:

```bash
sudo nano /boot/firmware/config.txt
```

2. At the end, under `[all]`, add:

```ini
dtoverlay=vc4-kms-v3d
dtoverlay=vc4-kms-dsi-ili9881-7inch
```

If the ribbon is in the Pi 5's other display port (CAM/DISP 0), use `dtoverlay=vc4-kms-dsi-ili9881-7inch,dsi0` instead.

3. Reboot. The screen can take up to a minute to show output on first boot; you should see a text console in portrait.
4. Let the kiosk user change screen brightness later (for night dimming):

```bash
ls /sys/class/backlight/          # note the name, e.g. 11-0045
echo 'SUBSYSTEM=="backlight", RUN+="/bin/chmod 0666 /sys/class/backlight/%k/brightness"' | sudo tee /etc/udev/rules.d/90-backlight.rules
sudo reboot
```

5. Test it: `echo 10 > /sys/class/backlight/*/brightness` dims the screen; `cat /sys/class/backlight/*/max_brightness` shows full brightness.

## Step 3: Wire and enable the speaker and mic

The MAX98357A amp and INMP441 mic share one I2S bus, and the built-in `googlevoicehat-soundcard` overlay drives both as a single 48 kHz sound card with no extra drivers.

**Wiring** (physical pin numbers on the Pi's 40-pin header; see the [wiring diagram](wiring.md#2-room-station-x7) for the full picture):

| Signal | Pi pin (GPIO) | MAX98357A amp | INMP441 mic |
| --- | --- | --- | --- |
| Bit clock | 12 (GPIO18) | BCLK | SCK |
| Word select | 35 (GPIO19) | LRC | WS |
| Audio out (Pi → amp) | 40 (GPIO21) | DIN | — |
| Audio in (mic → Pi) | 38 (GPIO20) | — | SD |
| Amp enable | 36 (GPIO16) | SD | — |
| Power | pin 2 (5V) / pin 1 (3.3V) | VIN (pin 2) | VDD (pin 1, 3.3V only) |
| Ground | pins 34 and 39 | GND (pin 34) | GND and L/R (pin 39) |

Tying the mic's L/R pin to ground makes it the left channel. Leave the amp's GAIN pin unconnected for 9 dB; tie it to GND through a 100 kΩ resistor for 15 dB if the speaker is too quiet.

**Enable and test:**

1. Add to `/boot/firmware/config.txt`, under `[all]`:

```ini
dtparam=audio=off
dtoverlay=googlevoicehat-soundcard
```

2. Reboot, then confirm the card appears for both playback and capture (it shows as `sndrpigooglevoi`):

```bash
aplay -l
arecord -l
```

3. Test the speaker, then record 5 seconds and play it back:

```bash
speaker-test -D plughw:CARD=sndrpigooglevoi -c 2 -t wav -l 1
arecord -D plughw:CARD=sndrpigooglevoi -c 2 -r 48000 -f S32_LE -d 5 test.wav
aplay -D plughw:CARD=sndrpigooglevoi test.wav
```

If the card does not appear on the Pi 5, or capture is silent, use `dtoverlay=max98357a` for the speaker alone and a small USB microphone for input. Everything after this step works the same either way.

## Step 4: Set up PipeWire with echo cancellation

PipeWire's WebRTC echo canceller creates a virtual speaker (`ec_sink`) and mic (`ec_source`); the intercom uses those, so the mic doesn't pick up the room speaker during a hands-free call.

1. Install PipeWire and keep the user's audio services running at boot without anyone logging in:

```bash
sudo apt install -y pipewire pipewire-pulse pipewire-alsa wireplumber libspa-0.2-modules pulseaudio-utils
sudo loginctl enable-linger pi
sudo reboot
```

2. Find the real speaker and mic names (look for `googlevoicehat` in each list):

```bash
pactl list short sinks
pactl list short sources
```

3. Create the echo-cancel config, replacing the two `target.object` values with the names from step 2:

```bash
mkdir -p ~/.config/pipewire/pipewire.conf.d
nano ~/.config/pipewire/pipewire.conf.d/60-echo-cancel.conf
```

```ini
context.modules = [
  { name = libpipewire-module-echo-cancel
    args = {
      library.name = aec/libspa-aec-webrtc
      node.latency = 1024/48000
      audio.channels = 1
      aec.args = {
        webrtc.gain_control = true
        webrtc.noise_suppression = true
        webrtc.extended_filter = false
      }
      capture.props = {
        node.name = "capture.ec_source"
        target.object = "alsa_input.REPLACE_WITH_MIC_NAME"
        node.passive = true
      }
      source.props = {
        node.name = "ec_source"
        node.description = "Intercom mic (echo cancelled)"
      }
      sink.props = {
        node.name = "ec_sink"
        node.description = "Intercom speaker (echo cancelled)"
      }
      playback.props = {
        node.name = "playback.ec_sink"
        target.object = "alsa_output.REPLACE_WITH_SPEAKER_NAME"
        node.passive = true
      }
    }
  }
]
```

4. Restart PipeWire and make the echo-cancelled devices the defaults (WirePlumber remembers this across reboots):

```bash
systemctl --user restart pipewire pipewire-pulse wireplumber
pactl set-default-sink ec_sink
pactl set-default-source ec_source
wpctl status
```

5. Test: play a sound through the speaker while recording, then listen back. The played sound should be mostly gone from the recording while your voice stays clear.

```bash
paplay /usr/share/sounds/alsa/Front_Center.wav & parecord --device=ec_source -d 6 ec-test.wav
paplay ec-test.wav
```

The Pi's HDMI audio outputs also show up in PipeWire; pinning `target.object` stops audio from ever going there by mistake.

## Step 5: Run the dashboard as a full-screen kiosk

The station auto-logs in on the console and starts `cage`, a one-app Wayland compositor, running Chromium full-screen on the room's Home Assistant dashboard. If Chromium ever exits, the console logs in again and restarts it.

1. Install the kiosk pieces and turn on console auto-login:

```bash
sudo apt install -y cage chromium swayidle
sudo raspi-config nonint do_boot_behaviour B2
```

On older Bookworm-based images the browser package and command are `chromium-browser` instead of `chromium`.

2. Create the kiosk script. It dims the screen after 2 minutes without a touch and brightens it on the next touch:

```bash
nano ~/kiosk.sh
```

```bash
#!/bin/sh
BL=$(ls -d /sys/class/backlight/* | head -n1)
MAX=$(cat "$BL/max_brightness")
swayidle -w timeout 120 "echo 15 > $BL/brightness" resume "echo $MAX > $BL/brightness" &
# Clear a stale profile lock left by a hostname change, a cloned card or a power cut
rm -f "$HOME/.config/chromium/Singleton"*
exec chromium --kiosk --force-dark-mode --noerrdialogs --disable-infobars --no-first-run \
  --ozone-platform=wayland --autoplay-policy=no-user-gesture-required \
  --check-for-update-interval=31536000 \
  "http://hub.local:8123/room-panels/room1"
```

```bash
chmod +x ~/kiosk.sh
```

3. Start the kiosk on the screen's console only (so SSH sessions are unaffected):

```bash
cat >> ~/.bash_profile <<'EOF'
if [ -z "$WAYLAND_DISPLAY" ] && [ "$(tty)" = "/dev/tty1" ]; then
  exec cage -s -- ~/kiosk.sh
fi
EOF
sudo reboot
```

4. Sign the panel in to Home Assistant. Either plug in a USB keyboard once and log in as a non-admin user such as `panel-room1` (Chromium keeps the login), or let the stations' fixed IPs skip the login with Home Assistant's `trusted_networks` auth provider on the hub.

If the screen never dims, your cage build may not support idle detection; dim on a schedule from Home Assistant instead (the backlight file from Step 2 accepts 0 to max brightness).

`--force-dark-mode` makes Home Assistant's default theme show in dark mode on the panel only. **Hiding Home Assistant's header and sidebar needs the Kiosk Mode component from HACS** (by NemesisRE); Home Assistant can't do it by itself. Install it, confirm it appears under Settings → Dashboards → Resources, keep the panel user non-admin, and add the `kiosk_mode` block to the dashboard. Full steps and troubleshooting: [home-assistant/README.md](../home-assistant/README.md#kiosk-mode-hacs).

**Browser Mod (optional).** The kiosk adds `?BrowserID=<hostname>` to the dashboard address (for example `intercom-main`), so each panel keeps the same Browser Mod ID even if Chromium's profile is reset. Set `BROWSER_ID=` in `~/.config/intercom-room.conf` to choose another ID, or `BROWSER_ID=none` to leave the address alone; an ID already in `DASHBOARD_URL` is kept. To register a panel once, point it at the Browser Mod panel, turn on **Register**, then put the dashboard back:

```bash
sed -i 's#^DASHBOARD_URL=.*#DASHBOARD_URL=https://<your-ha>/browser-mod#' ~/.config/intercom-room.conf
sudo systemctl restart getty@tty1      # turn on Register on the screen, then:
sed -i 's#^DASHBOARD_URL=.*#DASHBOARD_URL=https://<your-ha>/room-panels/<room>#' ~/.config/intercom-room.conf
sudo systemctl restart getty@tty1
```

The Browser Mod panel is normally shown only to admin users, so sign the panel in as an admin for the registration step if it doesn't appear.

The dashboard path `room-panels/room1` is an example; create one dashboard view per room on the hub with that room's call buttons, lights and doorbell camera.

## Step 6: Install the baresip intercom client

baresip registers the station as a SIP extension on the hub's Asterisk and auto-answers incoming intercom calls, so a call from another room or the door opens hands-free audio like the old MC602.

1. Install baresip and run it once to create its config folder, then type `q` to quit:

```bash
sudo apt install -y baresip
baresip
```

2. Set the room's SIP account (one line; use this room's extension and password from the hub):

```bash
echo '<sip:201@hub.local>;auth_pass=CHANGE_ME;answermode=auto;regint=600' > ~/.baresip/accounts
chmod 600 ~/.baresip/accounts
```

3. Edit `~/.baresip/config` so audio goes through the echo-cancelled devices from Step 4:

```ini
audio_player    pulse,ec_sink
audio_source    pulse,ec_source
audio_alert     pulse,ec_sink
```

In the same file's module list, make sure `module pulse.so` and `module g722.so` (wideband voice) are enabled, and comment out `module stdio.so` (the keyboard interface, not needed when running as a service) and any video modules.

4. Run baresip as a service that starts after PipeWire and restarts if it stops:

```bash
mkdir -p ~/.config/systemd/user
nano ~/.config/systemd/user/baresip.service
```

```ini
[Unit]
Description=Baresip intercom client
After=pipewire-pulse.service network-online.target
Wants=pipewire-pulse.service

[Service]
ExecStart=/usr/bin/baresip -f %h/.baresip
Restart=always
RestartSec=5

[Install]
WantedBy=default.target
```

```bash
systemctl --user daemon-reload
systemctl --user enable --now baresip
journalctl --user -u baresip -f      # watch it register; Ctrl+C to stop watching
```

5. On the hub, run `asterisk -rx "pjsip show endpoints"`; extension 201 should show as available. Call it from another extension: the station should answer by itself and you should hear each other.

`answermode=auto` means anyone can open audio into the room, as with the old intercom. For privacy in bedrooms, add a do-not-disturb switch on the room's dashboard that the hub's dialplan checks before connecting, rather than switching to manual answer.

## Step 7: Harden the station for years in a wall

Three changes keep a station running unattended: a hardware watchdog that reboots a frozen Pi, logs kept in RAM to spare the SD card, and automatic security updates.

1. Turn on the Pi 5's hardware watchdog (reboots it if the system hangs for 15 seconds):

```bash
sudo sed -i 's/^#\?RuntimeWatchdogSec=.*/RuntimeWatchdogSec=15/' /etc/systemd/system.conf
```

2. Keep the system log in RAM (it is lost on reboot, which is fine for a panel):

```bash
sudo sed -i 's/^#\?Storage=.*/Storage=volatile/; s/^#\?RuntimeMaxUse=.*/RuntimeMaxUse=30M/' /etc/systemd/journald.conf
```

3. Install automatic security updates:

```bash
sudo apt install -y unattended-upgrades
sudo dpkg-reconfigure -plow unattended-upgrades     # answer Yes
sudo reboot
```

4. After a day of normal use, check temperature and throttling (see the cooling notes in [design-notes.md](design-notes.md)):

```bash
vcgencmd measure_temp        # aim for under 70'C
vcgencmd get_throttled       # 0x0 means it never slowed down
```

Optional, once every station is stable: `sudo raspi-config nonint do_overlayfs 0` makes the SD card read-only so nothing can wear it or corrupt it on power loss. Changes then vanish on reboot, so automatic updates stop working; turn it off (`do_overlayfs 1`), update and turn it back on every few months.

## Step 8: Test, then clone to the other rooms

Tick off every check on the first station before cloning; a fault found now is fixed once instead of seven times.

- [ ] Pull the power and restore it: the dashboard appears on its own within about a minute
- [ ] Touch works across the whole screen, and the screen dims after 2 minutes idle
- [ ] Speaker test and mic recording are clear (Step 3)
- [ ] Echo test: the played sound is mostly gone from the recording (Step 4)
- [ ] `pjsip show endpoints` on the hub shows the extension as available
- [ ] A call from another extension auto-answers and both sides hear each other hands-free without echo
- [ ] The same call works with the faceplate fitted and the station in the wall
- [ ] After a day in the wall: temperature under 70 °C and `get_throttled` returns `0x0`

**Clone the card:**

1. Shut down (`sudo poweroff`), remove the card and save an image of it on your computer: on Mac or Linux `sudo dd if=/dev/<card> of=room-station.img bs=4M status=progress`; on Windows, Win32 Disk Imager's **Read**.
2. Write `room-station.img` to six more cards with Raspberry Pi Imager (**Use custom**).
3. Boot each new station on its own (they all start with the same name), then give it its own identity. With the install script this is one command, which asks for the new room, hostname and SIP extension:

```bash
ssh pi@intercom-room1.local
intercom-room-setup --reconfigure
```

By hand, the equivalent for Room 2 is:

```bash
sudo raspi-config nonint do_hostname intercom-room2
sudo rm -f /etc/ssh/ssh_host_* && sudo dpkg-reconfigure openssh-server
sudo rm /etc/machine-id && sudo systemd-machine-id-setup
sed -i 's/<sip:201@/<sip:202@/; s/auth_pass=[^;]*/auth_pass=ROOM2_PASSWORD/' ~/.baresip/accounts
sed -i 's#room-panels/room1#room-panels/room2#' ~/kiosk.sh
sudo reboot
```

4. Reserve the new station's IP in your router. If you used a per-room Home Assistant login rather than `trusted_networks`, sign the panel out and back in as that room's user.
5. Keep `room-station.img`: if a card ever fails, write a new one from it and repeat step 3.

## Installing the master station

Use the same script and answer **master** to the first question. The steps and
settings are the same as a room except for these:

| | Room | Master |
| --- | --- | --- |
| Display overlay | `vc4-kms-dsi-ili9881-7inch` | `vc4-kms-dsi-ili79600-10-1inch` (Touch Display 2, 10.1") |
| Audio overlay | `googlevoicehat-soundcard` (or `max98357a` with a USB mic) | `hifiberry-amp4pro,slave`, with HDMI audio off (`vc4-kms-v3d,noaudio`), display auto-detect off (`display_auto_detect=0`) and the HAT's own overlay not auto-loaded (`force_eeprom_read=0`) |
| Microphone | INMP441 on I2S (or USB) | reSpeaker Flex XVF3800 over USB |
| Echo cancel | MAX98357A out + INMP441 in | Amp4 Pro out + reSpeaker in |
| Speaker volume | 90% | 90%, with the Amp4 Pro's own **Digital** level capped at -12 dB so the small speakers can't be overdriven |
| Defaults | extension 2xx, auto-answer on | extension 200, Master, auto-answer off |
| `PSU_MAX_CURRENT=5000` | Only with a 5A buck | Yes: the Amp4 Pro supplies 5A |
| Screen rotation | 0 (portrait) | 90 (landscape; the 10.1" panel is portrait out of the box). The touch rotation is set to match. Use 270 if the picture is upside down |
| Page zoom (`KIOSK_SCALE`) | 1 | 1.5, so Home Assistant's cards are finger-sized on the 1920-pixel screen |

If the ribbon is in the Pi's **CAM/DISP 0** port, the script adds `,dsi0` to the
display overlay, the same as for a room (it asks which port you used).

**Already ran the room version on the master?** Copy the new script over and run
it again. When it asks *"Only change room / hostname / SIP extension?"*, answer
**No**, then choose **master**. It replaces the 7" display and room audio
settings, and comments out any display or audio `dtoverlay=` lines you added by
hand, so they don't clash. Check the result with:

```bash
intercom-room-setup --status
```

The **Boot config** section should show the 10.1" display overlay and
`hifiberry-amp4pro,slave` and HDMI audio off as **OK**, and the sound card list should include the
HiFiBerry and the reSpeaker.

To raise or lower the master's speaker limit, add `MASTER_AMP_DB=-6dB` (louder)
or `MASTER_AMP_DB=-18dB` (quieter) to `~/.config/intercom-room.conf`, then run
`intercom-room-setup --audio`.

### Rotating the screen

The 10.1" panel is natively portrait (1200 x 1920), so the master turns it
landscape in two places:

- **Picture:** `kiosk.sh` runs `wlr-randr --output DSI-1 --transform 90` inside
  cage before Chromium starts.
- **Touch:** the display overlay gets matching touch options, e.g.
  `dtoverlay=vc4-kms-dsi-ili79600-10-1inch,swapxy,invy` for 90 (checked on the master).

To change it later, run `intercom-room-setup --rotate` and reboot.

| If after the reboot... | Fix |
| --- | --- |
| The picture is upside down | Run `--rotate` and switch 90 to 270 (or back) |
| The picture is right but touches land in the wrong spot | Set `TOUCH_PARAMS=` in `~/.config/intercom-room.conf` to `swapxy,invy`, `swapxy,invx`, `swapxy` or `none` (one at a time), then `intercom-room-setup --update` and reboot |
| The picture is still portrait | Check `wlr-randr` is installed (`sudo apt install wlr-randr`) |

### Blank screen with only a mouse pointer

That means Chromium starts and immediately quits. Since installer v2.4 the kiosk
handles the common cause itself: if Chromium quits within 30 seconds twice in a
row, the kiosk moves the browser profile aside to
`~/.config/chromium.broken-<date>` and starts with a fresh one. A profile left
over from a different Chromium version caused this on the master. You may need
to sign in to Home Assistant once afterwards. Everything is logged in
`~/kiosk.log`.

To reset the profile by hand:

```bash
mv ~/.config/chromium ~/.config/chromium.old
sudo systemctl restart getty@tty1
```

## Seeing and using a panel's screen remotely (VNC over SSH)

Each station runs **wayvnc**, which shares exactly what the panel shows, rotated as on the screen, and lets you click and type on it. It listens only on the Pi itself (`127.0.0.1:5900`), so nothing on the network can connect to it directly: you reach it through SSH, which handles the login and encryption. wayvnc has no password of its own.

1. Open an SSH tunnel from your PC (Windows 10/11, macOS and Linux all have `ssh`):

   ```bash
   ssh -L 5901:localhost:5900 pi@intercom-main
   ```

   Keep that window open. Local port 5901 is used so it can't clash with a VNC server on your own PC.
2. In a VNC viewer (TigerVNC or RealVNC Viewer), connect to **`localhost:5901`**. RealVNC Viewer may warn that the connection is unencrypted: it is, but only inside the encrypted SSH tunnel, so it's safe to continue.
3. Close the viewer and the SSH window when you're done.

With PuTTY instead of `ssh`: Connection → SSH → Tunnels, source port `5901`, destination `localhost:5900`, **Add**, then connect as usual.

`intercom-room-setup --status` shows whether wayvnc is listening and warns if it is ever reachable from the network. Its messages go to `~/wayvnc.log`. Set `VNC=no` in `~/.config/intercom-room.conf` to turn it off, or `VNC_PORT=` to move it, then run `--update` and reboot.

## Updating a station after `git pull`

The installer copies itself to `/usr/local/bin/intercom-room-setup` (the
`intercom-room-setup` command, also used by the one-time audio service). A
`git pull` only updates the copy in your checkout. From v2.18 on,
`intercom-room-setup` notices a newer version in `~/raspberry-intercom` and uses
it, so `git pull` then `intercom-room-setup --update` is enough. On a station
still below v2.18 (the first line of `--status` shows the version), run the
checkout's copy once:

```bash
cd ~/raspberry-intercom
git pull
./scripts/install-room-station.sh --update
```

`--update`:

1. Installs the new version as `intercom-room-setup` (it prints `v2.4 -> v2.5`, for example).
2. Keeps all your saved answers (`~/.config/intercom-room.conf`), adding any new
   settings with their defaults.
3. Rewrites the kiosk script and the managed block in `config.txt`.
4. Restarts the screen, or tells you to reboot if the boot settings changed.

It doesn't reinstall packages or re-detect the audio. For a new audio setup, run
`intercom-room-setup --audio`. Running any other option (`--rotate`, `--psu`,
`--reconfigure`) from the checkout also installs the new version first.

`intercom-room-setup --status` shows which version is installed on the first line.

