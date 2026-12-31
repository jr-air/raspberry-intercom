#!/usr/bin/env bash
# =============================================================================
# install-room-station.sh  -  Intercom station setup for Raspberry Pi 5
#                             (room stations AND the master station)
#
# Room:     Raspberry Pi 5 + Touch Display 2 (7" or 5", landscape)
#           HiFiBerry Amp4 Pro + USB mini mic dongle
# Master:   Raspberry Pi 5 + Touch Display 2 (10.1")
#           HiFiBerry Amp4 Pro + reSpeaker Flex XVF3800 (USB mic)
# Every station runs off 22 V through its Amp4 Pro, which also powers the Pi.
# Software: Pi OS Lite 64-bit, cage + Chromium kiosk, PipeWire echo cancel,
#           baresip SIP client registered to Asterisk on the hub.
#
# Usage (run as the normal user, e.g. pi - NOT with sudo):
#   ./install-room-station.sh               Full install (asks room or master,
#                                           then the station details)
#   ./install-room-station.sh --reconfigure Change room / hostname / SIP
#                                           extension only (use on cloned cards)
#   ./install-room-station.sh --audio       Re-detect speaker/mic and rebuild
#                                           the echo-cancel setup
#   ./install-room-station.sh --status      Show what is configured / running
#   ./install-room-station.sh --psu         Change the 5A supply setting
#                                           (bootloader PSU_MAX_CURRENT)
#   ./install-room-station.sh --rotate      Change the screen rotation (and
#                                           the matching touch rotation)
#   ./install-room-station.sh --update      After 'git pull': install this
#                                           version and refresh the kiosk and
#                                           boot settings, keeping your answers
#   ./install-room-station.sh --voice       Add (or update) the voice assistant:
#                                           wake word on the panel, Whisper +
#                                           OpenAI + Piper on Home Assistant
#                                           (docs/voice-assistant.md)
#   ./install-room-station.sh --voice off   Turn the voice assistant off
#   ./install-room-station.sh --voice-key   Show the key Home Assistant asks
#                                           for when adding the voice device
#
# After a full install the Pi reboots; a one-time service then finds the
# speaker and mic, sets up echo cancellation and starts the intercom.
# Progress is logged to ~/intercom-setup.log
# =============================================================================
set -euo pipefail

SCRIPT_VERSION="2.22"
INSTALL_PATH="/usr/local/bin/intercom-room-setup"
ORIG_ARGS=("$@")   # kept for handing over to a newer checkout copy
CONF="$HOME/.config/intercom-room.conf"
LOG="$HOME/intercom-setup.log"
BOOTCFG="/boot/firmware/config.txt"
EC_CONF="$HOME/.config/pipewire/pipewire.conf.d/60-echo-cancel.conf"
AUDIO_DONE="$HOME/.config/intercom-room.audio-done"
UNIT_DIR="$HOME/.config/systemd/user"

# ---------- helpers ----------------------------------------------------------
c_bold=$'\e[1m'; c_green=$'\e[32m'; c_yellow=$'\e[33m'; c_red=$'\e[31m'; c_off=$'\e[0m'
info()  { printf '%s==>%s %s\n' "$c_green" "$c_off" "$*"; }
warn()  { printf '%sWARNING:%s %s\n' "$c_yellow" "$c_off" "$*" >&2; }
die()   { printf '%sERROR:%s %s\n' "$c_red" "$c_off" "$*" >&2; exit 1; }

# ask "Prompt" "default"  -> prints the answer
ask() {
  local prompt=$1 default=${2-} reply
  if [[ -n $default ]]; then
    read -rp "$prompt [$default]: " reply
    printf '%s' "${reply:-$default}"
  else
    read -rp "$prompt: " reply
    printf '%s' "$reply"
  fi
}

# yesno "Question" y|n  -> returns 0 for yes
yesno() {
  local prompt=$1 default=${2:-y} reply hint
  [[ $default == y ]] && hint="Y/n" || hint="y/N"
  read -rp "$prompt [$hint]: " reply
  reply=${reply:-$default}
  [[ ${reply,,} == y* ]]
}

slugify() {
  printf '%s' "$1" | tr '[:upper:]' '[:lower:]' | tr -cs 'a-z0-9' '-' | sed 's/^-*//; s/-*$//'
}

apt_get() {
  sudo DEBIAN_FRONTEND=noninteractive apt-get -y \
    -o Dpkg::Options::=--force-confdef -o Dpkg::Options::=--force-confold "$@"
}

# Install only the packages this OS release actually has.
install_pkgs() {
  local p avail=()
  for p in "$@"; do
    if apt-cache show "$p" >/dev/null 2>&1; then avail+=("$p"); else warn "Package '$p' not available, skipping"; fi
  done
  ((${#avail[@]})) && apt_get install "${avail[@]}"
}

load_conf() {
  [[ -f $CONF ]] || die "No configuration found at $CONF. Run the full install first."
  # shellcheck source=/dev/null
  source "$CONF"
  MIC_TYPE=usb          # every station uses a USB microphone
}

save_conf() {
  volume_api_defaults
  voice_defaults
  mkdir -p "$(dirname "$CONF")"
  {
    echo "# Intercom station settings (written by intercom-room-setup v$SCRIPT_VERSION)"
    printf 'STATION_TYPE=%q\n'  "${STATION_TYPE:-room}"
    printf 'ROOM=%q\n'          "$ROOM"
    printf 'STATION_HOST=%q\n'  "$STATION_HOST"
    printf 'SIP_EXT=%q\n'       "$SIP_EXT"
    printf 'SIP_PASS=%q\n'      "$SIP_PASS"
    printf 'HUB_HOST=%q\n'      "$HUB_HOST"
    printf 'DASHBOARD_URL=%q\n' "$DASHBOARD_URL"
    printf 'ANSWERMODE=%q\n'    "$ANSWERMODE"
    printf 'MIC_TYPE=%q\n'      "$MIC_TYPE"
    printf 'DSI_PORT=%q\n'      "$DSI_PORT"
    if [[ -n ${DISPLAY_SIZE:-} ]]; then printf 'DISPLAY_SIZE=%q\n'  "$DISPLAY_SIZE"; fi
    printf 'DISPLAY_ROTATE=%q\n' "${DISPLAY_ROTATE:-0}"
    printf 'TOUCH_PARAMS=%q\n'  "${TOUCH_PARAMS:-auto}"
    printf 'KIOSK_SCALE=%q\n'   "${KIOSK_SCALE:-1}"
    printf 'PSU_5A=%q\n'        "${PSU_5A:-no}"
    printf 'DIM_AFTER=%q\n'     "${DIM_AFTER:-120}"
    printf 'DIM_LEVEL=%q\n'     "${DIM_LEVEL:-15}"
    printf 'VNC=%q\n'           "${VNC:-yes}"
    printf 'VNC_PORT=%q\n'      "${VNC_PORT:-5900}"
    printf 'VOLUME_API=%q\n'    "$VOLUME_API"
    printf 'VOLUME_PORT=%q\n'   "$VOLUME_PORT"
    printf 'VOLUME_TOKEN=%q\n'  "$VOLUME_TOKEN"
    printf 'VOICE=%q\n'         "$VOICE"
    printf 'VOICE_NAME=%q\n'    "$VOICE_NAME"
    printf 'VOICE_WAKE=%q\n'    "$VOICE_WAKE"
    printf 'VOICE_PORT=%q\n'    "$VOICE_PORT"
    printf 'VOICE_LVA_REF=%q\n' "$VOICE_LVA_REF"
    if [[ -n ${AMP_DB:-} ]]; then printf 'AMP_DB=%q\n' "$AMP_DB"; fi
    if [[ -n ${BROWSER_ID:-} ]]; then printf 'BROWSER_ID=%q\n' "$BROWSER_ID"; fi
  } > "$CONF"
  chmod 600 "$CONF"
}

# ---------- questions --------------------------------------------------------
is_master() { [[ ${STATION_TYPE:-room} == master ]]; }

ask_type() {
  echo
  echo "${c_bold}Station type${c_off}"
  echo "  room   - 7\" or 5\" display (landscape), HiFiBerry Amp4 Pro, USB mini mic"
  echo "  master - 10.1\" display, HiFiBerry Amp4 Pro, reSpeaker Flex USB mic"
  while :; do
    STATION_TYPE=$(ask "Is this a room or the master station? (room/master)" "${STATION_TYPE:-room}")
    STATION_TYPE=${STATION_TYPE,,}
    [[ $STATION_TYPE == room || $STATION_TYPE == master ]] && break
    warn "Type room or master."
  done
}

ask_identity() {
  local slug
  echo
  echo "${c_bold}Station details${c_off}"
  local def_room=${ROOM:-} def_ext=${SIP_EXT:-} def_ans
  if is_master; then def_room=${ROOM:-Master}; def_ext=${SIP_EXT:-200}; fi
  while :; do
    ROOM=$(ask "Station name (e.g. Room01, Gameroom, Master)" "$def_room")
    slug=$(slugify "$ROOM")
    [[ -n $slug ]] && break
    warn "Please enter a room name."
  done

  while :; do
    STATION_HOST=$(ask "Hostname for this station" "intercom-$slug")
    STATION_HOST=${STATION_HOST,,}
    [[ $STATION_HOST =~ ^[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?$ ]] && break
    warn "Use lowercase letters, numbers and dashes only (max 63 characters)."
  done

  while :; do
    SIP_EXT=$(ask "SIP extension for this station (e.g. 201, master 200)" "$def_ext")
    [[ $SIP_EXT =~ ^[0-9]{2,6}$ ]] && break
    warn "The extension must be 2-6 digits."
  done

  while :; do
    local p1 p2
    read -rsp "SIP password for extension $SIP_EXT${SIP_PASS:+ (Enter keeps current)}: " p1; echo
    if [[ -z $p1 && -n ${SIP_PASS:-} ]]; then break; fi
    read -rsp "Repeat password: " p2; echo
    if [[ -z $p1 ]]; then warn "Password cannot be empty."; continue; fi
    if [[ $p1 != "$p2" ]]; then warn "Passwords do not match."; continue; fi
    if [[ $p1 =~ [[:space:]\;\<\>\"] ]]; then warn "Password cannot contain spaces, ; < > or \"."; continue; fi
    SIP_PASS=$p1; break
  done

  HUB_HOST=$(ask "Hub hostname or IP (Home Assistant + Asterisk)" "${HUB_HOST:-hass.snowbeats.com}")
  DASHBOARD_URL=$(ask "Dashboard URL for this station" "${DASHBOARD_URL:-https://$HUB_HOST/room-panels/$slug}")

  # Rooms auto-answer like the old MC602; the master rings by default.
  if [[ -n ${ANSWERMODE:-} ]]; then def_ans=$ANSWERMODE; elif is_master; then def_ans=manual; else def_ans=auto; fi
  if yesno "Auto-answer intercom calls (like the old MC602)?" "$([[ $def_ans == auto ]] && echo y || echo n)"; then
    ANSWERMODE=auto
  else
    ANSWERMODE=manual
  fi
}

ask_hardware() {
  echo
  echo "${c_bold}Hardware${c_off}"
  MIC_TYPE=usb
  if is_master; then
    echo "Master: HiFiBerry Amp4 Pro speaker output, reSpeaker Flex USB microphone."
  else
    echo "Room: HiFiBerry Amp4 Pro speaker output (left channel), USB mini microphone."
  fi
  if ! is_master; then
    while :; do
      DISPLAY_SIZE=$(ask "Touch Display 2 size: 7 or 5 (inches)" "${DISPLAY_SIZE:-7}")
      [[ $DISPLAY_SIZE == 7 || $DISPLAY_SIZE == 5 ]] && break
    done
  fi
  while :; do
    DSI_PORT=$(ask "Display ribbon is in which Pi 5 port: 1 (DISP 1, default) or 0 (CAM/DISP 0)" "${DSI_PORT:-1}")
    [[ $DSI_PORT == 0 || $DSI_PORT == 1 ]] && break
  done

  ask_rotation
  ask_psu
}

ask_rotation() {
  local def=${DISPLAY_ROTATE:-}
  [[ -z $def ]] && def=90
  echo
  echo "${c_bold}Screen rotation${c_off}"
  echo "Touch Display 2 screens are portrait out of the box; every station mounts its"
  echo "screen landscape, so it needs 90 or 270."
  echo "If the picture comes out upside down, run: $INSTALL_PATH --rotate"
  while :; do
    DISPLAY_ROTATE=$(ask "Rotation in degrees (0, 90, 180, 270)" "$def")
    [[ $DISPLAY_ROTATE =~ ^(0|90|180|270)$ ]] && break
    warn "Use 0, 90, 180 or 270."
  done
  TOUCH_PARAMS=${TOUCH_PARAMS:-auto}
  default_scale
}

# Page zoom for the kiosk browser. The 10.1" master is 1920 px wide, so at
# 100 % Home Assistant's cards come out small; 150 % makes them finger-sized.
default_scale() {
  if [[ -z ${KIOSK_SCALE:-} ]]; then
    if is_master; then KIOSK_SCALE=1.5; else KIOSK_SCALE=1; fi
  fi
}

# Touch controller parameters for the display overlay, matching the rotation.
# The kernel inverts first, then swaps X/Y. TOUCH_PARAMS overrides (or "none").
touch_params() {
  if [[ ${TOUCH_PARAMS:-auto} != auto ]]; then
    [[ $TOUCH_PARAMS == none ]] || printf ',%s' "$TOUCH_PARAMS"
    return 0
  fi
  case ${DISPLAY_ROTATE:-0} in
    90)  printf ',swapxy,invy' ;;   # confirmed on the master (10.1")
    180) printf ',invx,invy' ;;
    270) printf ',swapxy,invx' ;;
    *)   : ;;
  esac
}

ask_psu() {
  echo
  echo "${c_bold}Power supply limit (PSU_MAX_CURRENT=5000)${c_off}"
  echo "Every station is powered through its HiFiBerry Amp4 Pro, whose 5V regulator is"
  echo "rated for 5A, so yes is the right answer unless you power it another way."
  echo "Power fed in through the GPIO pins cannot tell the Pi 5 how much current it"
  echo "can supply, so the Pi assumes 3A, shows low-power"
  echo "warnings and limits its USB ports to 600 mA. Setting PSU_MAX_CURRENT=5000 in"
  echo "the bootloader tells the Pi it has a full 5A supply."
  echo "${c_yellow}WARNING:${c_off} only say yes if this station's 5V comes from a converter really"
  echo "rated for 5A or more, set to 5.1-5.2V. With a weaker supply the Pi will draw"
  echo "more than it can give, and can brown out, corrupt the SD card or overheat the"
  echo "converter. If unsure, say no - the station still works, with harmless warnings."
  local def_psu=${PSU_5A:-}
  [[ -z $def_psu ]] && def_psu=yes
  if yesno "Is this station powered by a 5A (or larger) 5V supply?" "$([[ $def_psu == yes ]] && echo y || echo n)"; then
    PSU_5A=yes
  else
    PSU_5A=no
  fi
}

print_summary() {
  echo
  echo "${c_bold}Summary${c_off}"
  echo "  Station type:    ${STATION_TYPE:-room}"
  echo "  Name:            $ROOM"
  echo "  Hostname:        $STATION_HOST"
  echo "  SIP account:     $SIP_EXT@$HUB_HOST ($ANSWERMODE answer)"
  echo "  Dashboard:       $DASHBOARD_URL"
  [[ -n ${MIC_TYPE:-} ]] && echo "  Mic:             $MIC_TYPE"
  [[ -n ${DSI_PORT:-} ]] && echo "  Display port:    DISP $DSI_PORT"
  is_master || echo "  Display:         Touch Display 2, ${DISPLAY_SIZE:-7}\""
  echo "  Rotation:        ${DISPLAY_ROTATE:-0} degrees (touch: ${TOUCH_PARAMS:-auto})"
  echo "  Page zoom:       ${KIOSK_SCALE:-1}x"
  [[ -n ${PSU_5A:-} ]] && echo "  5A supply:       $PSU_5A$([[ ${PSU_5A:-} == yes ]] && echo ' (PSU_MAX_CURRENT=5000 will be set)')"
  echo
}

write_psu_limit() {
  local cfg
  cfg=$(mktemp)
  if ! rpi-eeprom-config > "$cfg" 2>/dev/null; then
    warn "Could not read the bootloader config (rpi-eeprom-config). PSU_MAX_CURRENT not changed."
    rm -f "$cfg"; return 0
  fi
  if [[ ${PSU_5A:-no} == yes ]]; then
    if grep -q '^PSU_MAX_CURRENT=5000$' "$cfg"; then
      info "PSU_MAX_CURRENT=5000 already set"
    else
      info "Setting PSU_MAX_CURRENT=5000 in the bootloader (applies at next reboot)"
      sed -i '/^PSU_MAX_CURRENT=/d' "$cfg"
      echo 'PSU_MAX_CURRENT=5000' >> "$cfg"
      sudo rpi-eeprom-config --apply "$cfg" || warn "Could not apply the bootloader config."
    fi
  elif grep -q '^PSU_MAX_CURRENT=' "$cfg"; then
    info "Removing PSU_MAX_CURRENT from the bootloader (applies at next reboot)"
    sed -i '/^PSU_MAX_CURRENT=/d' "$cfg"
    sudo rpi-eeprom-config --apply "$cfg" || warn "Could not apply the bootloader config."
  fi
  rm -f "$cfg"
}

# ---------- configuration writers --------------------------------------------
set_hostname() {
  local current
  current=$(hostname)
  if [[ $current != "$STATION_HOST" ]]; then
    info "Setting hostname to $STATION_HOST"
    sudo raspi-config nonint do_hostname "$STATION_HOST"
  fi
}

write_boot_config() {
  info "Configuring display and audio overlays in $BOOTCFG"
  [[ -f $BOOTCFG ]] || die "$BOOTCFG not found - is this Raspberry Pi OS (Bookworm or newer)?"
  [[ -f $BOOTCFG.before-intercom ]] || sudo cp "$BOOTCFG" "$BOOTCFG.before-intercom"
  sudo sed -i '/^# >>> intercom-room/,/^# <<< intercom-room/d' "$BOOTCFG"
  sudo sed -i 's/^dtparam=audio=on/dtparam=audio=off/' "$BOOTCFG"
  # Display/audio overlays added by hand (e.g. while troubleshooting) would
  # clash with the managed block below, so comment them out.
  # (any display overlay, and any other I2S sound overlay, which would fight the
  # Amp4 Pro for the I2S pins)
  sudo sed -i -E '/^dtoverlay=vc4-kms-v3d/! s/^(dtoverlay=(vc4-kms-dsi-|hifiberry-|[a-z0-9-]*(sound|audio|dac|amp|max98)[a-z0-9,=-]*).*)$/# \1   # replaced by the intercom block below/' "$BOOTCFG"

  local display_overlay audio_overlay
  if is_master; then
    display_overlay="vc4-kms-dsi-ili79600-10-1inch"   # Touch Display 2, 10.1"
  else
    display_overlay="vc4-kms-dsi-ili9881-${DISPLAY_SIZE:-7}inch"   # Touch Display 2, 7" or 5"
  fi
  # Pi 5: the I2S clock mode is fixed in the overlay, so the Amp4 Pro must be
  # told to run as clock slave, and HDMI audio must be off.
  audio_overlay="hifiberry-amp4pro,slave"
  sudo sed -i -E 's/^dtoverlay=vc4-kms-v3d$/dtoverlay=vc4-kms-v3d,noaudio/' "$BOOTCFG"
  # The screen and the Amp4 Pro are set up by the overlays below, so stop the
  # firmware from guessing the display and from loading the HAT's own
  # (non-slave) overlay from its EEPROM.
  sudo sed -i -E 's/^display_auto_detect=1/display_auto_detect=0/' "$BOOTCFG"
  [[ $DSI_PORT == 0 ]] && display_overlay+=",dsi0"
  display_overlay+=$(touch_params)

  {
    echo "# >>> intercom-room (managed by intercom-room-setup - edit with the script)"
    echo "[all]"
    grep -q '^display_auto_detect=0' "$BOOTCFG" || echo "display_auto_detect=0"
    echo "force_eeprom_read=0"
    grep -q '^dtoverlay=vc4-kms-v3d' "$BOOTCFG" || echo "dtoverlay=vc4-kms-v3d,noaudio"
    echo "dtoverlay=$display_overlay"
    grep -q '^dtparam=audio=off' "$BOOTCFG" || echo "dtparam=audio=off"
    echo "dtoverlay=$audio_overlay"
    echo "# <<< intercom-room"
  } | sudo tee -a "$BOOTCFG" >/dev/null
}

write_backlight_rule() {
  info "Allowing screen brightness control"
  echo 'SUBSYSTEM=="backlight", RUN+="/bin/chmod 0666 /sys/class/backlight/%k/brightness"' \
    | sudo tee /etc/udev/rules.d/90-intercom-backlight.rules >/dev/null
}

write_kiosk() {
  info "Setting up the full-screen dashboard (cage + Chromium)"
  cat > "$HOME/kiosk.sh" <<'EOF'
#!/usr/bin/env bash
# Started by ~/.bash_profile on tty1. Settings come from intercom-room.conf.
# shellcheck source=/dev/null
source "$HOME/.config/intercom-room.conf"
# Everything this script and Chromium print goes to ~/kiosk.log (new each start).
exec >"$HOME/kiosk.log" 2>&1
echo "kiosk start $(date)"
BROWSER=$(command -v chromium || command -v chromium-browser || true)
if [[ -z $BROWSER ]]; then
  echo "ERROR: Chromium is not installed (sudo apt install chromium)"; sleep 30; exit 1
fi
BL=$(ls -d /sys/class/backlight/* 2>/dev/null | head -n1 || true)
if [[ -n $BL ]] && command -v swayidle >/dev/null; then
  MAX=$(cat "$BL/max_brightness")
  echo "$MAX" > "$BL/brightness" 2>/dev/null || true
  swayidle -w timeout "${DIM_AFTER:-120}" "echo ${DIM_LEVEL:-15} > $BL/brightness" \
                 resume "echo $MAX > $BL/brightness" &
fi
# Rotate and zoom the screen in cage (the compositor), not in Chromium:
# Chromium's own --force-device-scale-factor breaks up the page on a rotated
# screen. The touch rotation is set in config.txt.
if [[ ${DISPLAY_ROTATE:-0} != 0 || ${KIOSK_SCALE:-1} != 1 ]] && command -v wlr-randr >/dev/null; then
  OUT=$(wlr-randr 2>/dev/null | awk '/^[A-Z]/{print $1; exit}')
  echo "output '$OUT': rotate ${DISPLAY_ROTATE:-0}, scale ${KIOSK_SCALE:-1}"
  if [[ -n $OUT ]] && timeout 5 wlr-randr --output "$OUT" \
       --transform "${DISPLAY_ROTATE:-0}" --scale "${KIOSK_SCALE:-1}"; then
    sleep 1   # let the new size settle before Chromium opens full screen
  else
    echo "WARNING: wlr-randr failed - trying rotation only"
    [[ -n $OUT ]] && timeout 5 wlr-randr --output "$OUT" --transform "${DISPLAY_ROTATE:-0}" || true
  fi
fi
# Remote screen: wayvnc shares what cage shows (after the rotation above).
# It listens on 127.0.0.1 only, so it can't be reached over the network -
# only through an SSH tunnel (ssh -L 5901:localhost:5900 pi@<station>).
# It has no password of its own; SSH does the logging in and the encryption.
# VNC=no in the .conf turns it off.
if [[ ${VNC:-yes} != no ]] && command -v wayvnc >/dev/null; then
  echo "wayvnc on 127.0.0.1:${VNC_PORT:-5900} (SSH tunnel only)"
  ( while :; do
      wayvnc --log-level=warning 127.0.0.1 "${VNC_PORT:-5900}" >>"$HOME/wayvnc.log" 2>&1
      sleep 5
    done ) &
fi
# Give the panel a fixed Browser Mod ID (BROWSER_ID in the .conf, default the
# hostname). Browser Mod keeps its ID in the browser's storage, which is lost
# if the profile is reset below; passing it in the address keeps the same ID,
# so the panel stays registered. An ID already in DASHBOARD_URL is kept.
URL=$DASHBOARD_URL
if [[ ${BROWSER_ID:-} != none && $URL != *BrowserID=* ]]; then
  [[ $URL == *\?* ]] && sep='&' || sep='?'
  URL="$URL${sep}BrowserID=${BROWSER_ID:-$(hostname)}"
fi
echo "starting $BROWSER $URL"
# Clear a stale profile lock left by a hostname change, a cloned card or a
# power cut ("profile appears to be in use by another computer").
rm -f "$HOME/.config/chromium/Singleton"* 2>/dev/null || true
# Skip the "Chromium didn't shut down correctly" bar after a power cut.
PREFS="$HOME/.config/chromium/Default/Preferences"
if [[ -f $PREFS ]]; then
  sed -i 's/"exited_cleanly":false/"exited_cleanly":true/; s/"exit_type":"[^"]*"/"exit_type":"Normal"/' "$PREFS"
fi
# --force-dark-mode: the page reports "prefers dark", so Home Assistant's
# default theme shows in dark mode on the panel (other devices unaffected).
#
# Chromium is restarted if it exits. If it dies within 30 seconds twice in a
# row, the profile is assumed broken (e.g. left over from another Chromium
# version) and is moved aside to ~/.config/chromium.broken-<date>, so the
# panel recovers by itself instead of sitting on a blank screen.
fails=0
while :; do
  rm -f "$HOME/.config/chromium/Singleton"* 2>/dev/null || true
  start=$(date +%s)
  "$BROWSER" --kiosk --force-dark-mode --noerrdialogs --disable-infobars --no-first-run \
    --ozone-platform=wayland --password-store=basic \
    --autoplay-policy=no-user-gesture-required \
    --check-for-update-interval=31536000 \
    "$URL"
  rc=$?
  if (( $(date +%s) - start < 30 )); then fails=$((fails + 1)); else fails=0; fi
  echo "$(date): Chromium exited (code $rc), quick failures in a row: $fails"
  if (( fails >= 2 )) && [[ -d $HOME/.config/chromium ]]; then
    BROKEN="$HOME/.config/chromium.broken-$(date +%Y%m%d-%H%M%S)"
    echo "$(date): moving the Chromium profile aside to $BROKEN"
    mv "$HOME/.config/chromium" "$BROKEN"
    ls -dt "$HOME"/.config/chromium.broken-* 2>/dev/null | tail -n +3 | xargs -r rm -rf
    fails=0
  fi
  if (( fails >= 2 )); then sleep 30; else sleep 3; fi   # back off if it keeps failing
done
EOF
  chmod +x "$HOME/kiosk.sh"

  touch "$HOME/.bash_profile"
  sed -i '/^# >>> intercom-kiosk/,/^# <<< intercom-kiosk/d' "$HOME/.bash_profile"
  cat >> "$HOME/.bash_profile" <<'EOF'
# >>> intercom-kiosk (managed by intercom-room-setup)
if [ -z "$WAYLAND_DISPLAY" ] && [ "$(tty)" = "/dev/tty1" ]; then
  exec cage -s -- "$HOME/kiosk.sh"
fi
# <<< intercom-kiosk
EOF
  info "Enabling console auto-login on the screen"
  sudo raspi-config nonint do_boot_behaviour B2
}

write_baresip_account() {
  mkdir -p "$HOME/.baresip"
  # sip_autoanswer=yes: answer at once when the hub sends an auto-answer header
  # (used when this panel starts a call from its dashboard, and for all-calls).
  printf '<sip:%s@%s>;auth_pass=%s;answermode=%s;sip_autoanswer=yes;regint=600\n' \
    "$SIP_EXT" "$HUB_HOST" "$SIP_PASS" "$ANSWERMODE" > "$HOME/.baresip/accounts"
  chmod 600 "$HOME/.baresip/accounts"
}

write_baresip_config() {
  info "Writing baresip (SIP intercom) configuration"
  local moddir m
  moddir=$(dirname "$(find /usr/lib -path '*baresip*' -name 'pulse.so' 2>/dev/null | head -n1)")
  [[ -n $moddir && $moddir != "." ]] || die "baresip pulse module not found - did the baresip install fail?"

  mkdir -p "$HOME/.baresip"
  [[ -f $HOME/.baresip/config && ! -f $HOME/.baresip/config.orig ]] && cp "$HOME/.baresip/config" "$HOME/.baresip/config.orig"
  {
    echo "# Written by intercom-room-setup v$SCRIPT_VERSION"
    echo "poll_method             epoll"
    echo "sip_listen              0.0.0.0:5060"
    echo "call_local_timeout      120"
    echo "call_max_calls          4"
    echo "audio_player            pulse,ec_sink"
    echo "audio_source            pulse,ec_source"
    echo "audio_alert             pulse,ec_sink"
    echo "ausrc_srate             48000"
    echo "auplay_srate            48000"
    echo "module_path             $moddir"
    for m in g722 g711 opus pulse; do
      [[ -f $moddir/$m.so ]] && echo "module                  $m.so"
    done
    for m in uuid account; do
      [[ -f $moddir/$m.so ]] && echo "module_tmp              $m.so"
    done
    for m in menu ctrl_tcp; do
      [[ -f $moddir/$m.so ]] && echo "module_app              $m.so"
    done
    echo "ctrl_tcp_listen         127.0.0.1:4444"
  } > "$HOME/.baresip/config"
  write_baresip_account
}

# ---------- speaker volume API (for Home Assistant) ---------------------------
# A tiny HTTP service so Home Assistant can read and set this station's speaker
# volume (the PipeWire default speaker). On by default on the master, off on
# rooms (VOLUME_API=yes in the .conf turns it on). Every request needs the
# header "Authorization: Bearer <VOLUME_TOKEN>"; the token is made here once.
volume_api_defaults() {
  if [[ -z ${VOLUME_API:-} ]]; then
    if is_master; then VOLUME_API=yes; else VOLUME_API=no; fi
  fi
  VOLUME_PORT=${VOLUME_PORT:-8765}
  if [[ -z ${VOLUME_TOKEN:-} ]]; then
    VOLUME_TOKEN=$(head -c 24 /dev/urandom | od -An -tx1 | tr -d ' \n')
  fi
}

write_volume_api() {
  mkdir -p "$UNIT_DIR" "$HOME/.local/bin"
  if [[ ${VOLUME_API:-no} != yes ]]; then
    systemctl --user disable --now intercom-volume.service 2>/dev/null || true
    return 0
  fi
  info "Setting up the speaker volume service for Home Assistant (port ${VOLUME_PORT:-8765})"
  cat > "$HOME/.local/bin/intercom-volume-api" <<'PYEOF'
#!/usr/bin/env python3
"""Lets Home Assistant read and set this station's speaker volume.

GET  /volume                    -> {"volume": 40, "muted": false}
POST /volume  {"volume": 55}    and/or {"muted": true}
Every request needs the header:  Authorization: Bearer <VOLUME_TOKEN>
Settings (VOLUME_PORT, VOLUME_TOKEN) come from ~/.config/intercom-room.conf.
"""
import hmac
import json
import os
import re
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SINK = "@DEFAULT_AUDIO_SINK@"


def load_conf(path):
    conf = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            m = re.match(r"^([A-Z0-9_]+)=(.*)$", line.strip())
            if m:
                conf[m.group(1)] = m.group(2).strip().strip("'\"")
    return conf


CONF = load_conf(os.path.expanduser("~/.config/intercom-room.conf"))
TOKEN = CONF.get("VOLUME_TOKEN", "")
PORT = int(CONF.get("VOLUME_PORT", "8765") or 8765)


def wpctl(*args):
    return subprocess.run(["wpctl", *args], capture_output=True, text=True,
                          timeout=5, check=True).stdout


def get_state():
    out = wpctl("get-volume", SINK)
    m = re.search(r"Volume:\s*([0-9.]+)", out)
    if not m:
        raise RuntimeError(out.strip() or "no default speaker")
    return {"volume": round(float(m.group(1)) * 100), "muted": "[MUTED]" in out}


def as_bool(v):
    if isinstance(v, str):
        return v.strip().lower() in ("1", "true", "on", "yes")
    return bool(v)


def set_state(data):
    if "volume" in data:
        vol = max(0, min(100, int(round(float(data["volume"])))))
        wpctl("set-volume", "-l", "1.0", SINK, f"{vol / 100:.2f}")
    if "muted" in data:
        wpctl("set-mute", SINK, "1" if as_bool(data["muted"]) else "0")


class Handler(BaseHTTPRequestHandler):
    def send_json(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def allowed(self):
        if self.path.split("?")[0] != "/volume":
            self.send_json(404, {"error": "not found"})
            return False
        got = self.headers.get("Authorization", "").encode()
        if not hmac.compare_digest(got, f"Bearer {TOKEN}".encode()):
            self.send_json(401, {"error": "unauthorized"})
            return False
        return True

    def do_GET(self):
        if not self.allowed():
            return
        try:
            self.send_json(200, get_state())
        except Exception as e:  # report it, keep serving
            self.send_json(500, {"error": str(e)})

    def do_POST(self):
        if not self.allowed():
            return
        try:
            n = min(int(self.headers.get("Content-Length", "0") or 0), 1024)
            data = json.loads(self.rfile.read(n) or b"{}")
            if not isinstance(data, dict):
                raise ValueError("expected a JSON object")
            set_state(data)
            self.send_json(200, get_state())
        except (ValueError, TypeError) as e:
            self.send_json(400, {"error": str(e)})
        except Exception as e:
            self.send_json(500, {"error": str(e)})

    def log_message(self, fmt, *args):  # keep the journal quiet
        pass


if __name__ == "__main__":
    if len(TOKEN) < 16:
        sys.exit("VOLUME_TOKEN missing in ~/.config/intercom-room.conf - run intercom-room-setup --update")
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
PYEOF
  chmod 755 "$HOME/.local/bin/intercom-volume-api"
  cat > "$UNIT_DIR/intercom-volume.service" <<'EOF'
[Unit]
Description=Intercom speaker volume API for Home Assistant
After=pipewire-pulse.service wireplumber.service network-online.target
Wants=pipewire-pulse.service wireplumber.service

[Service]
ExecStart=/usr/bin/python3 %h/.local/bin/intercom-volume-api
Restart=always
RestartSec=5

[Install]
WantedBy=default.target
EOF
  systemctl --user daemon-reload || true
  systemctl --user enable intercom-volume.service 2>/dev/null || true
  systemctl --user restart intercom-volume.service 2>/dev/null || true
}

write_user_services() {
  info "Creating the intercom services"
  mkdir -p "$UNIT_DIR"
  cat > "$UNIT_DIR/baresip.service" <<'EOF'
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
EOF

  cat > "$UNIT_DIR/intercom-finish.service" <<EOF
[Unit]
Description=Finish intercom audio setup (runs once after install)
After=pipewire-pulse.service wireplumber.service
Wants=pipewire-pulse.service wireplumber.service
ConditionPathExists=!%h/.config/intercom-room.audio-done

[Service]
Type=oneshot
ExecStart=$INSTALL_PATH --finish

[Install]
WantedBy=default.target
EOF
  rm -f "$AUDIO_DONE"
  systemctl --user daemon-reload || true
  systemctl --user enable baresip.service intercom-finish.service || \
    warn "Could not enable user services now; they will be enabled after reboot if you run '$INSTALL_PATH --audio'."
}

write_hardening() {
  info "Enabling hardware watchdog, RAM logging and automatic security updates"
  sudo sed -i 's/^#\?RuntimeWatchdogSec=.*/RuntimeWatchdogSec=15/' /etc/systemd/system.conf
  grep -q '^RuntimeWatchdogSec=' /etc/systemd/system.conf || \
    echo 'RuntimeWatchdogSec=15' | sudo tee -a /etc/systemd/system.conf >/dev/null
  sudo sed -i 's/^#\?Storage=.*/Storage=volatile/; s/^#\?RuntimeMaxUse=.*/RuntimeMaxUse=30M/' /etc/systemd/journald.conf
  printf 'APT::Periodic::Update-Package-Lists "1";\nAPT::Periodic::Unattended-Upgrade "1";\n' \
    | sudo tee /etc/apt/apt.conf.d/20auto-upgrades >/dev/null
}

# ---------- audio detection (runs after reboot) ------------------------------
wait_for_pulse() {
  local _
  for _ in $(seq 1 60); do pactl info >/dev/null 2>&1 && return 0; sleep 2; done
  return 1
}

detect_and_write_audio() {
  load_conf
  echo "---- $(date) : audio setup ----"
  wait_for_pulse || die "PipeWire is not running (pactl info failed)."

  local sink="" src=""
  for _ in $(seq 1 30); do
    # Speaker: the Amp4 Pro, never HDMI and never the USB mic's own playback
    # device.
    sink=$(pactl list short sinks | awk '{print $2}' | grep '^alsa_output' | grep -vi hdmi | grep -vi usb | head -n1 || true)
    [[ -z $sink ]] && sink=$(pactl list short sinks | awk '{print $2}' | grep '^alsa_output' | grep -vi hdmi | head -n1 || true)
    # Mic: the USB microphone (the master's reSpeaker first if present).
    src=$(pactl list short sources | awk '{print $2}' | grep '^alsa_input' | grep -iE 'respeaker|xvf|seeed' | head -n1 || true)
    [[ -z $src ]] && src=$(pactl list short sources | awk '{print $2}' | grep '^alsa_input' | grep -i usb | head -n1 || true)
    [[ -z $src ]] && src=$(pactl list short sources | awk '{print $2}' | grep '^alsa_input' | head -n1 || true)
    [[ -n $sink && -n $src ]] && break
    sleep 2
  done
  [[ -n $sink ]] || die "No speaker found. Check that the Amp4 Pro is seated and that 'aplay -l' lists it."
  [[ -n $src  ]] || die "No microphone found. Check that the USB mic is plugged in and that 'arecord -l' lists it."
  echo "Speaker: $sink"
  echo "Mic:     $src"

  mkdir -p "$(dirname "$EC_CONF")"
  cat > "$EC_CONF" <<EOF
# Written by intercom-room-setup v$SCRIPT_VERSION - WebRTC echo cancellation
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
        target.object = "$src"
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
        target.object = "$sink"
        node.passive = true
      }
    }
  }
]
EOF

  systemctl --user restart pipewire pipewire-pulse wireplumber
  wait_for_pulse || die "PipeWire did not come back after restart."
  for _ in $(seq 1 30); do
    pactl list short sinks | grep -q 'ec_sink' && pactl list short sources | grep -q 'ec_source' && break
    sleep 1
  done
  pactl list short sinks | grep -q 'ec_sink' || die "Echo-cancel devices did not appear. See: journalctl --user-unit pipewire"

  pactl set-default-sink ec_sink
  pactl set-default-source ec_source
  pactl set-sink-volume ec_sink 90% || true
  limit_amp

  systemctl --user restart baresip.service || true
  touch "$AUDIO_DONE"
  echo "Audio setup complete."
}

# On 22V the Amp4 Pro can deliver about 30W per channel, far more than the
# speakers can take: the master's two 3W PUI speakers in series per side, or a
# room's 5W (8W max) PUI AS09008PO. Cap its digital volume so that 100% in
# software stays safe. Raise AMP_DB in the .conf (e.g. -9dB) if you need more.
limit_amp() {
  local card db
  if is_master; then db=${AMP_DB:-${MASTER_AMP_DB:--12dB}}; else db=${AMP_DB:--10dB}; fi
  card=$(aplay -l 2>/dev/null | awk -F'[ :]' '/hifiberry/ {print $2; exit}')
  if [[ -z $card ]]; then
    warn "HiFiBerry card not found in 'aplay -l' - is dtoverlay=hifiberry-amp4pro,slave active?"
    return 0
  fi
  if amixer -c "$card" sset Digital -- "$db" >/dev/null 2>&1; then
    echo "Amp4 Pro digital volume capped at $db (card $card)"
    sudo alsactl store "$card" 2>/dev/null || true
  else
    warn "Could not set the Amp4 Pro 'Digital' volume - check 'amixer -c $card scontrols'."
  fi
}

# ---------- voice assistant (optional) ----------------------------------------
# Linux Voice Assistant (LVA, Open Home Foundation): listens for a wake word on
# this panel with microWakeWord, then streams the request to Home Assistant
# Assist, which runs speech-to-text (Whisper), the conversation agent (OpenAI)
# and text-to-speech (Piper) and sends the reply back to be spoken here.
# LVA looks like an ESPHome voice device to Home Assistant (port 6053).
# It shares the echo-cancelled mic and speaker with the intercom, and a small
# helper mutes the wake word while the panel is in an intercom call.
# Set up with:  intercom-room-setup --voice      (docs/voice-assistant.md)
LVA_REPO="https://github.com/OHF-Voice/linux-voice-assistant.git"
LVA_DIR="$HOME/linux-voice-assistant"
VOICE_DIR="$HOME/.config/intercom-voice"
VOICE_BUILTIN="okay_nabu hey_jarvis hey_mycroft alexa okay_computer hey_home_assistant hey_luna hey_morgan choo_choo_homie"

voice_defaults() {
  VOICE=${VOICE:-no}
  VOICE_NAME=${VOICE_NAME:-"${STATION_HOST:-$(hostname)} voice"}
  VOICE_WAKE=${VOICE_WAKE:-okay_nabu}
  VOICE_PORT=${VOICE_PORT:-6053}
  VOICE_LVA_REF=${VOICE_LVA_REF:-latest}
}

# A wake word model by its ID: a built-in one, or one you copied to
# ~/linux-voice-assistant/wakewords/custom/microwakeword/ (.tflite + .json).
voice_model_exists() {
  local d
  [[ -d $LVA_DIR/wakewords ]] || return 0      # not cloned yet: checked later
  for d in internal custom downloaded; do
    [[ -f $LVA_DIR/wakewords/$d/microwakeword/$1.json || -f $LVA_DIR/wakewords/$d/openwakeword/$1.json ]] && return 0
  done
  return 1
}

ask_voice() {
  voice_defaults
  echo
  echo "${c_bold}Voice assistant${c_off} - say a wake word, then ask Home Assistant (and OpenAI) anything."
  echo "Speech is turned into text and back by Whisper and Piper on Home Assistant."
  echo "Built-in wake words: $VOICE_BUILTIN"
  echo "(A custom microWakeWord model works too - see docs/voice-assistant.md.)"
  while :; do
    VOICE_WAKE=$(ask "Wake word" "$VOICE_WAKE")
    VOICE_WAKE=${VOICE_WAKE// /_}; VOICE_WAKE=${VOICE_WAKE,,}
    voice_model_exists "$VOICE_WAKE" && break
    warn "No wake word model '$VOICE_WAKE' in $LVA_DIR/wakewords - pick one from the list."
  done
  VOICE_NAME=$(ask "Name of this voice device in Home Assistant" "$VOICE_NAME")
  VOICE=yes
}

install_lva() {
  info "Installing Linux Voice Assistant (wake word on this panel, speech handled by Home Assistant)"
  install_pkgs git build-essential libmpv-dev mpv python3-venv python3-dev libasound2-plugins pulseaudio-utils
  python3 -c 'import sys; sys.exit(sys.version_info < (3, 11))' \
    || die "Linux Voice Assistant needs Python 3.11 or newer (Pi OS Bookworm or later)."

  if [[ -d $LVA_DIR/.git ]]; then
    git -C "$LVA_DIR" fetch --quiet --tags origin || warn "Could not fetch Linux Voice Assistant updates - keeping the installed version."
  else
    git clone --quiet "$LVA_REPO" "$LVA_DIR" || die "Could not download Linux Voice Assistant from $LVA_REPO"
  fi
  local ref=$VOICE_LVA_REF have=""
  if [[ $ref == latest ]]; then
    ref=$(git -C "$LVA_DIR" tag --sort=-v:refname | grep -E '^v?[0-9]+\.[0-9]+\.[0-9]+$' | head -n1 || true)
    [[ -n $ref ]] || ref=origin/main
  fi
  git -C "$LVA_DIR" -c advice.detachedHead=false checkout --quiet "$ref" || die "Linux Voice Assistant has no version '$ref'."
  echo "Linux Voice Assistant version: $ref ($(git -C "$LVA_DIR" rev-parse --short HEAD))"

  mkdir -p "$VOICE_DIR"
  [[ -f $VOICE_DIR/installed-ref ]] && have=$(cat "$VOICE_DIR/installed-ref")
  if [[ $have != "$(git -C "$LVA_DIR" rev-parse HEAD)" || ! -x $LVA_DIR/.venv/bin/python ]]; then
    info "Building Linux Voice Assistant (a few minutes the first time)"
    (cd "$LVA_DIR" && python3 script/setup) || die "Linux Voice Assistant setup failed - see the messages above."
    git -C "$LVA_DIR" rev-parse HEAD > "$VOICE_DIR/installed-ref"
  else
    echo "Already built."
  fi
  voice_model_exists "$VOICE_WAKE" || {
    warn "Wake word '$VOICE_WAKE' not found in this version - using okay_nabu."
    VOICE_WAKE=okay_nabu
  }
}

# One argument per word for the systemd ExecStart line (quotes and % escaped).
systemd_quote() {
  local a out=""
  for a in "$@"; do
    a=${a//\\/\\\\}; a=${a//\"/\\\"}; a=${a//%/%%}
    out+=" \"$a\""
  done
  printf '%s' "${out# }"
}

write_voice_service() {
  voice_defaults
  mkdir -p "$UNIT_DIR" "$VOICE_DIR" "$HOME/.local/bin"
  chmod 700 "$VOICE_DIR"
  if [[ ${VOICE:-no} != yes ]]; then
    systemctl --user disable --now intercom-voice.service intercom-voice-callguard.service 2>/dev/null || true
    return 0
  fi
  [[ -x $LVA_DIR/.venv/bin/python ]] || die "Linux Voice Assistant is not installed. Run: $INSTALL_PATH --voice"
  info "Writing the voice assistant services (wake word: $VOICE_WAKE, name: $VOICE_NAME)"

  # Silent mute/unmute sounds: the call guard mutes the wake word at the start
  # of every intercom call, and a chime in the call would be distracting.
  python3 - "$VOICE_DIR/silence.wav" <<'PYEOF'
import sys, wave
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000)
    w.writeframes(b"\0\0" * 1600)
PYEOF

  # Mic: the echo-cancelled intercom mic, so the wake word and the stop word
  # still work while the panel is talking. Speaker: the echo-cancelled
  # speaker, so the assistant's own voice is removed from the mic.
  local args
  args=$(systemd_quote "$LVA_DIR/.venv/bin/python" -m linux_voice_assistant \
    --name "$VOICE_NAME" \
    --audio-input-device "Intercom mic" \
    --audio-output-device "pulse/ec_sink" \
    --wake-model "$VOICE_WAKE" \
    --stop-model stop \
    --preferences-file "$VOICE_DIR/preferences.json" \
    --port "$VOICE_PORT" \
    --enable-encryption \
    --encryption-key-file "$VOICE_DIR/encryption.key" \
    --mute-sound "$VOICE_DIR/silence.wav" \
    --unmute-sound "$VOICE_DIR/silence.wav" \
    --enable-sendspin-bridge 0 \
    --peripheral-host 127.0.0.1)

  cat > "$UNIT_DIR/intercom-voice.service" <<EOF
# Written by intercom-room-setup v$SCRIPT_VERSION - change settings with: $INSTALL_PATH --voice
[Unit]
Description=Voice assistant (Linux Voice Assistant: wake word -> Home Assistant Assist)
After=pipewire-pulse.service wireplumber.service network-online.target intercom-finish.service
Wants=pipewire-pulse.service wireplumber.service

[Service]
WorkingDirectory=$LVA_DIR
ExecStartPre=/bin/sh -c 'for i in \$\$(seq 1 60); do pactl list short sources | grep -q ec_source && exit 0; sleep 2; done; exit 1'
ExecStart=$args
Restart=always
RestartSec=10

[Install]
WantedBy=default.target
EOF

  cat > "$HOME/.local/bin/intercom-voice-callguard" <<'PYEOF'
#!/usr/bin/env python3
"""Mutes the voice assistant's wake word while this panel is in an intercom call.

Listens to baresip's events (ctrl_tcp, 127.0.0.1:4444) and tells Linux Voice
Assistant to mute / unmute over its local peripheral API (127.0.0.1:6055/v1).
Only unmutes what it muted itself: a mute set from Home Assistant (for example
by do-not-disturb) is left alone.
Runs with Linux Voice Assistant's own Python (it has the websockets package).
"""
import asyncio
import json
import logging

from websockets.asyncio.client import connect

BARESIP = ("127.0.0.1", 4444)
LVA_URI = "ws://127.0.0.1:6055/v1"
CALL_START = {"CALL_INCOMING", "CALL_OUTGOING", "CALL_RINGING", "CALL_PROGRESS",
              "CALL_ANSWERED", "CALL_ESTABLISHED"}
CALL_END = {"CALL_CLOSED"}

logging.basicConfig(level=logging.INFO, format="%(message)s")
log = logging.getLogger("callguard")


class Guard:
    def __init__(self):
        self.calls = set()
        self.ws = None
        self.lva_muted = None      # mute state reported by LVA
        self.we_muted = False      # we muted it for a call

    async def apply(self):
        if self.ws is None or self.lva_muted is None:
            return
        if self.calls and not self.we_muted:
            if not self.lva_muted:
                log.info("Intercom call - muting the wake word")
                await self.ws.send(json.dumps({"command": "mute_mic"}))
                self.we_muted = True
        elif not self.calls and self.we_muted:
            log.info("Call over - unmuting the wake word")
            await self.ws.send(json.dumps({"command": "unmute_mic"}))
            self.we_muted = False

    async def lva_loop(self):
        while True:
            try:
                async with connect(LVA_URI) as ws:
                    await ws.send(json.dumps({"command": "peripheral_status", "data": {"status": "started"}}))
                    await ws.send(json.dumps({"command": "peripheral_status", "data": {"status": "connected"}}))
                    self.ws = ws
                    log.info("Connected to the voice assistant")
                    async for raw in ws:
                        msg = json.loads(raw)
                        ev, data = msg.get("event"), msg.get("data") or {}
                        if ev in ("snapshot", "muted") and "muted" in data:
                            self.lva_muted = bool(data["muted"])
                            if not self.lva_muted and not self.calls:
                                self.we_muted = False
                            await self.apply()
            except Exception as exc:  # LVA restarting: try again
                log.debug("Voice assistant connection: %s", exc)
            self.ws = None
            self.lva_muted = None
            await asyncio.sleep(3)

    async def baresip_loop(self):
        while True:
            try:
                reader, writer = await asyncio.open_connection(*BARESIP)
                log.info("Connected to baresip")
                while True:
                    # netstring: <length>:<json>,
                    size = int((await reader.readuntil(b":"))[:-1])
                    body = await reader.readexactly(size)
                    await reader.readexactly(1)
                    msg = json.loads(body)
                    if not msg.get("event"):
                        continue
                    kind = msg.get("type", "")
                    call = msg.get("id") or msg.get("peeruri") or "call"
                    if kind in CALL_START:
                        self.calls.add(call)
                    elif kind in CALL_END:
                        self.calls.discard(call)
                    else:
                        continue
                    await self.apply()
            except Exception as exc:  # baresip restarting: no calls left
                log.debug("baresip connection: %s", exc)
            self.calls.clear()
            await self.apply()
            await asyncio.sleep(3)


async def main():
    g = Guard()
    await asyncio.gather(g.lva_loop(), g.baresip_loop())


if __name__ == "__main__":
    asyncio.run(main())
PYEOF
  chmod 755 "$HOME/.local/bin/intercom-voice-callguard"

  cat > "$UNIT_DIR/intercom-voice-callguard.service" <<EOF
# Written by intercom-room-setup v$SCRIPT_VERSION
[Unit]
Description=Mute the voice assistant's wake word during intercom calls
After=intercom-voice.service baresip.service
Wants=intercom-voice.service

[Service]
ExecStart=$LVA_DIR/.venv/bin/python %h/.local/bin/intercom-voice-callguard
Restart=always
RestartSec=5

[Install]
WantedBy=default.target
EOF
  systemctl --user daemon-reload || true
  systemctl --user enable intercom-voice.service intercom-voice-callguard.service 2>/dev/null || true
  systemctl --user restart intercom-voice.service intercom-voice-callguard.service 2>/dev/null || true
}

# Home Assistant's discovery card names the device "lva-<MAC>", not by its
# friendly name: take it from the service log, or work it out the same way.
voice_device_id() {
  local id iface
  id=$(journalctl --user-unit intercom-voice.service -b --no-pager -o cat 2>/dev/null \
       | sed -n 's/.*Device name: \(lva-[0-9a-f]*\).*/\1/p' | tail -n1)
  if [[ -z $id ]]; then
    iface=$(ip route show default 2>/dev/null | awk '{print $5; exit}')
    [[ -n $iface && -r /sys/class/net/$iface/address ]] \
      && id="lva-$(tr -d ':\n' < "/sys/class/net/$iface/address" | tr 'A-F' 'a-f')"
  fi
  printf '%s' "${id:-unknown}"
}

# The key Home Assistant asks for when you add this panel's voice device.
show_voice_key() {
  echo "Discovered in Home Assistant as: $(voice_device_id)  (becomes '$VOICE_NAME' once added)"
  local _
  for _ in $(seq 1 15); do [[ -s $VOICE_DIR/encryption.key ]] && break; sleep 1; done
  if [[ -s $VOICE_DIR/encryption.key ]]; then
    # To the screen only, never into the log file.
    if [[ ${1:-} == tty ]] && { : >/dev/tty; } 2>/dev/null; then
      echo "     Encryption key for Home Assistant: $(cat "$VOICE_DIR/encryption.key")" >/dev/tty
    elif [[ ${1:-} != tty ]]; then
      echo "Encryption key for Home Assistant: $(cat "$VOICE_DIR/encryption.key")"
    else
      echo "     Show the encryption key with: $INSTALL_PATH --voice-key"
    fi
  else
    warn "No encryption key yet - check: journalctl --user-unit intercom-voice -n 30"
  fi
}

setup_voice() {
  preflight
  load_conf
  voice_defaults
  if [[ ${1:-} == off ]]; then
    VOICE=no; save_conf; write_voice_service
    echo "Voice assistant turned off (the files stay in $LVA_DIR; remove it with: rm -rf $LVA_DIR)."
    echo "Also delete its device from Home Assistant: Settings > Devices & services > ESPHome."
    return 0
  fi
  [[ -f $AUDIO_DONE ]] || warn "The intercom audio is not set up yet (run: $INSTALL_PATH --audio). The voice assistant waits for it."
  # Clone first, so the wake word answer can be checked against the models.
  exec > >(tee -a "$LOG") 2>&1
  echo "---- $(date) : voice assistant setup v$SCRIPT_VERSION ----"
  install_lva
  ask_voice
  save_conf
  write_voice_service
  echo
  info "Voice assistant running. Next, in Home Assistant (docs/voice-assistant.md):"
  echo "  1. Settings > Devices & services: this panel is discovered as ESPHome '$(voice_device_id)'. Add it."
  echo "     If it is not, add ESPHome by hand: host $(hostname -I 2>/dev/null | awk '{print $1}'), port $VOICE_PORT."
  show_voice_key tty
  echo "     (show it again any time with: $INSTALL_PATH --voice-key)"
  echo "  2. On the device page, set Assistant to your Whisper + OpenAI + Piper assistant."
  echo "  3. Say \"${VOICE_WAKE//_/ }\" and ask something."
}

# ---------- modes --------------------------------------------------------------
preflight() {
  [[ $EUID -ne 0 ]] || die "Run this as your normal user (e.g. pi), not with sudo. It will ask for sudo when needed."
  use_newer_checkout
  sudo -v || die "This user needs sudo rights."
  if ! grep -qa 'Raspberry Pi 5' /proc/device-tree/model 2>/dev/null; then
    warn "This does not look like a Raspberry Pi 5 ($(tr -d '\0' </proc/device-tree/model 2>/dev/null || echo unknown))."
    yesno "Continue anyway?" n || exit 1
  fi
  # Running a newer copy (e.g. from a git checkout)? Make it the installed one,
  # so intercom-room-setup and the --finish service use the same version.
  install_self
}

# Run as intercom-room-setup but a git checkout has a newer version (after a
# 'git pull')? Hand over to the checkout's copy, which then installs itself, so
# 'git pull' + 'intercom-room-setup --update' always runs the latest version.
use_newer_checkout() {
  local me src newer v
  me=$(readlink -f "${BASH_SOURCE[0]}")
  [[ $me == "$INSTALL_PATH" ]] || return 0
  [[ -z ${INTERCOM_HANDOFF:-} ]] || return 0
  src="${INTERCOM_REPO:-$HOME/raspberry-intercom}/scripts/install-room-station.sh"
  [[ -f $src ]] || return 0
  v=$(sed -n 's/^SCRIPT_VERSION="\(.*\)"/\1/p' "$src" | head -n1)
  [[ -n $v && $v != "$SCRIPT_VERSION" ]] || return 0
  newer=$(printf '%s\n%s\n' "$v" "$SCRIPT_VERSION" | sort -V | tail -n1)
  if [[ $newer == "$v" ]]; then
    echo "Found v$v in $src (installed: v$SCRIPT_VERSION) - using it."
    INTERCOM_HANDOFF=1 exec bash "$src" "${ORIG_ARGS[@]}"
  fi
}

install_self() {
  local src old
  src=$(readlink -f "${BASH_SOURCE[0]}")
  if [[ $src != "$INSTALL_PATH" ]]; then
    old=$(sed -n 's/^SCRIPT_VERSION="\(.*\)"/\1/p' "$INSTALL_PATH" 2>/dev/null || true)
    sudo install -m 0755 "$src" "$INSTALL_PATH"
    if [[ -n $old && $old != "$SCRIPT_VERSION" ]]; then
      echo "Updated $INSTALL_PATH: v$old -> v$SCRIPT_VERSION"
    fi
  fi
}

update_station() {
  preflight
  load_conf
  exec > >(tee -a "$LOG") 2>&1
  echo "Refreshing station '$ROOM' with installer v$SCRIPT_VERSION (your saved answers are kept)"
  local before after
  before=$(md5sum "$BOOTCFG" 2>/dev/null | cut -d' ' -f1)
  command -v wlr-randr >/dev/null || install_pkgs wlr-randr
  [[ ${VNC:-yes} == no ]] || command -v wayvnc >/dev/null || install_pkgs wayvnc
  if [[ -z ${DISPLAY_ROTATE:-} ]] && is_master; then DISPLAY_ROTATE=90; fi
  default_scale
  save_conf            # adds any settings new in this version, with defaults
  write_boot_config
  write_kiosk
  write_baresip_account
  systemctl --user restart baresip.service 2>/dev/null || true
  write_volume_api
  if [[ ${VOICE:-no} == yes ]]; then
    write_voice_service
    echo "Voice assistant settings refreshed (update Linux Voice Assistant itself with: $INSTALL_PATH --voice)"
  fi
  after=$(md5sum "$BOOTCFG" 2>/dev/null | cut -d' ' -f1)
  if [[ $before != "$after" ]]; then
    echo "Boot settings changed - reboot to apply: sudo reboot"
  else
    echo "Restarting the screen..."
    sudo systemctl restart getty@tty1 || true
    echo "Done. No reboot needed."
  fi
}

finish_reboot() {
  echo
  if yesno "Reboot now to apply everything?" y; then
    info "Rebooting. Log: $LOG"
    sudo reboot
  else
    echo "Reboot later with: sudo reboot"
  fi
}

full_install() {
  preflight
  echo "${c_bold}Intercom station installer v$SCRIPT_VERSION${c_off}"
  if [[ -f $CONF ]]; then
    # shellcheck source=/dev/null
    source "$CONF"
    echo "This station is already set up as '$ROOM' ($STATION_HOST, extension $SIP_EXT)."
    if yesno "Only change room / hostname / SIP extension?" y; then
      reconfigure; return
    fi
  fi

  ask_type
  ask_identity
  ask_hardware
  print_summary
  yesno "Install with these settings?" y || die "Cancelled - nothing was changed."

  # Everything below is logged.
  exec > >(tee -a "$LOG") 2>&1
  echo "---- $(date) : install v$SCRIPT_VERSION ----"

  install_self
  save_conf

  info "Updating the system (this can take 10+ minutes)"
  apt_get update
  apt_get full-upgrade

  info "Installing packages"
  install_pkgs pipewire pipewire-pulse pipewire-alsa wireplumber libspa-0.2-modules \
               pulseaudio-utils alsa-utils cage swayidle wlr-randr wayvnc baresip unattended-upgrades
  # Browser: Pi OS Trixie and later ship 'chromium'; only Bookworm needs the
  # older 'chromium-browser' name.
  apt_get install chromium || apt_get install chromium-browser || die "Could not install Chromium."

  info "Keeping audio services running without a login"
  sudo loginctl enable-linger "$USER"

  set_hostname
  write_boot_config
  write_backlight_rule
  write_kiosk
  write_baresip_config
  write_user_services
  write_volume_api
  write_hardening
  write_psu_limit

  echo
  info "Install finished."
  echo "After the reboot the screen shows the dashboard, and a one-time service"
  echo "detects the speaker and mic and starts the intercom (about 1-2 minutes)."
  echo "Check progress over SSH:  tail -f $LOG"
  echo "Check status:             $INSTALL_PATH --status"
  echo "Connect again with:       ssh $USER@$STATION_HOST.local"
  finish_reboot
}

reconfigure() {
  preflight
  load_conf
  local old_host=$STATION_HOST old_ext=$SIP_EXT
  echo "Current: '$ROOM' - $STATION_HOST - extension $SIP_EXT"
  ask_identity
  print_summary
  yesno "Apply these settings?" y || die "Cancelled - nothing was changed."

  exec > >(tee -a "$LOG") 2>&1
  echo "---- $(date) : reconfigure $old_host/$old_ext -> $STATION_HOST/$SIP_EXT ----"
  [[ ${VOICE_NAME:-} == "$old_host voice" ]] && VOICE_NAME="$STATION_HOST voice"
  save_conf
  write_baresip_account
  write_kiosk
  set_hostname
  if [[ ${VOICE:-no} == yes ]]; then
    # A cloned card must not reuse the voice device's identity or key.
    rm -f "$VOICE_DIR/encryption.key" "$VOICE_DIR/preferences.json"
    write_voice_service
    echo "Voice assistant: add '$VOICE_NAME' in Home Assistant after the reboot ($INSTALL_PATH --voice-key shows its key)."
  fi

  if yesno "Is this a cloned SD card? (regenerates SSH keys and machine ID - recommended for clones)" y; then
    info "Regenerating SSH host keys and machine ID"
    sudo rm -f /etc/ssh/ssh_host_*
    sudo dpkg-reconfigure -f noninteractive openssh-server
    sudo rm -f /etc/machine-id
    sudo systemd-machine-id-setup
    echo "Note: your computer will warn that the SSH host key changed. Remove the old entry with:"
    echo "  ssh-keygen -R $old_host.local"
  fi
  echo "Remember to reserve this station's IP address in your router."
  echo "If the dashboard asks for a login, sign in as this station's Home Assistant user."
  finish_reboot
}

show_status() {
  load_conf
  echo "${c_bold}Station${c_off}: $ROOM (${STATION_TYPE:-room}) - $(hostname) - extension $SIP_EXT@$HUB_HOST ($ANSWERMODE) - installer v$SCRIPT_VERSION"
  echo "Dashboard: $DASHBOARD_URL"
  echo
  echo "${c_bold}Boot config${c_off} (display + audio overlays)"
  grep -nE '^[[:space:]]*#?[[:space:]]*dtoverlay=(vc4-kms-dsi-|hifiberry)' "$BOOTCFG" 2>/dev/null | sed 's/^/  /' || echo "  none found"
  local want_disp want_audio="hifiberry-amp4pro,slave"
  if is_master; then want_disp=ili79600-10-1inch; else want_disp=ili9881-${DISPLAY_SIZE:-7}inch; fi
  grep -q "^dtoverlay=vc4-kms-dsi-$want_disp" "$BOOTCFG" 2>/dev/null \
    && echo "  Display overlay: OK ($want_disp)" || echo "  Display overlay: ${c_yellow}expected $want_disp${c_off}"
  grep -q "^dtoverlay=$want_audio" "$BOOTCFG" 2>/dev/null \
    && echo "  Audio overlay:   OK ($want_audio)" || echo "  Audio overlay:   ${c_yellow}expected $want_audio${c_off}"
  grep -qE '^dtoverlay=vc4-kms-v3d.*noaudio' "$BOOTCFG" 2>/dev/null \
    && echo "  HDMI audio:      OK (off)" || echo "  HDMI audio:      ${c_yellow}expected dtoverlay=vc4-kms-v3d,noaudio${c_off}"
  grep -q '^display_auto_detect=0' "$BOOTCFG" 2>/dev/null \
    && echo "  Display detect:  OK (off)" || echo "  Display detect:  ${c_yellow}expected display_auto_detect=0${c_off}"
  grep -qE '^(force_eeprom_read=0|dtoverlay=[[:space:]]*$)' "$BOOTCFG" 2>/dev/null \
    && echo "  HAT auto-load:   OK (off)" || echo "  HAT auto-load:   ${c_yellow}expected force_eeprom_read=0${c_off}"
  echo "  Sound cards:"; aplay -l 2>/dev/null | grep '^card' | sed 's/^/    /' || true
  echo
  echo "${c_bold}Audio${c_off}"
  if [[ -f $AUDIO_DONE ]]; then echo "  Echo-cancel setup: done"; else echo "  Echo-cancel setup: NOT done (run: $INSTALL_PATH --audio)"; fi
  echo "  Default speaker: $(pactl get-default-sink 2>/dev/null || echo '?')"
  echo "  Default mic:     $(pactl get-default-source 2>/dev/null || echo '?')"
  echo
  echo "${c_bold}Services${c_off}"
  for s in pipewire wireplumber baresip; do
    printf '  %-12s %s\n' "$s" "$(systemctl --user is-active "$s" 2>/dev/null || true)"
  done
  if [[ ${VOLUME_API:-no} == yes ]]; then
    printf '  %-12s %s\n' volume-api "$(systemctl --user is-active intercom-volume.service 2>/dev/null || true) - http://$(hostname -I 2>/dev/null | awk '{print $1}'):${VOLUME_PORT:-8765}/volume (token: grep VOLUME_TOKEN $CONF)"
  fi
  if [[ ${VOICE:-no} == yes ]]; then
    printf '  %-12s %s\n' voice "$(systemctl --user is-active intercom-voice.service 2>/dev/null || true) - '$VOICE_NAME', wake word ${VOICE_WAKE//_/ }, discovered as $(voice_device_id), port $VOICE_PORT (call guard: $(systemctl --user is-active intercom-voice-callguard.service 2>/dev/null || true))"
  else
    printf '  %-12s %s\n' voice "off (add it with: $INSTALL_PATH --voice)"
  fi
  local vnc_listen
  vnc_listen=$(ss -ltnH 2>/dev/null | awk -v p=":${VNC_PORT:-5900}" '$4 ~ p"$" {print $4}' | head -n1)
  if [[ ${VNC:-yes} == no ]]; then
    printf '  %-12s %s\n' wayvnc "off (VNC=no)"
  elif [[ -z $vnc_listen ]]; then
    printf '  %-12s %s\n' wayvnc "${c_yellow}not listening${c_off} (see ~/wayvnc.log)"
  elif [[ $vnc_listen == 127.0.0.1:* ]]; then
    printf '  %-12s %s\n' wayvnc "listening on $vnc_listen (SSH tunnel only)"
  else
    printf '  %-12s %s\n' wayvnc "${c_yellow}listening on $vnc_listen - reachable from the network!${c_off}"
  fi
  local reg
  # The journal is kept in memory only (no per-user journal files), so read
  # the user service's messages from the system journal.
  reg=$( { journalctl --user -u baresip --since "-2h" --no-pager 2>/dev/null; journalctl --user-unit baresip --since "-2h" --no-pager 2>/dev/null; } | grep -iE 'regist|binding|[0-9]{3} [A-Z][a-z]|timeout|could not|unauthor|forbidden' | tail -n 1 | sed 's/^.*baresip[^:]*: //' || true)
  echo "  SIP registration: ${reg:-no recent messages (restart baresip to see one)}"
  echo "  Hub address:      $HUB_HOST -> $(getent hosts "$HUB_HOST" 2>/dev/null | awk '{print $1}' | head -n1 || echo '?')"
  echo
  echo "${c_bold}Health${c_off}"
  echo "  $(vcgencmd measure_temp 2>/dev/null || echo 'temp: ?')   $(vcgencmd get_throttled 2>/dev/null || echo 'throttled: ?') (0x0 = good)"
  echo "  Bootloader PSU_MAX_CURRENT: $(rpi-eeprom-config 2>/dev/null | sed -n 's/^PSU_MAX_CURRENT=//p' | grep . || echo 'not set (Pi assumes 3A)')"
  echo
  echo "Recent intercom log:"
  journalctl --user-unit baresip -n 8 --no-pager 2>/dev/null || journalctl --user -u baresip -n 8 --no-pager 2>/dev/null || true
}

case "${1:-}" in
  ""|--install)    full_install ;;
  --reconfigure)   reconfigure ;;
  --finish)        exec >>"$LOG" 2>&1; detect_and_write_audio ;;
  --audio)         exec > >(tee -a "$LOG") 2>&1; rm -f "$AUDIO_DONE"; detect_and_write_audio ;;
  --status)        show_status ;;
  --update)        update_station ;;
  --rotate)        preflight; load_conf
                   DISPLAY_ROTATE=""; ask_rotation
                   if yesno "Touch: work it out from the rotation (recommended)? No = enter touch options by hand" y; then
                     TOUCH_PARAMS=auto
                   else
                     TOUCH_PARAMS=$(ask "Touch options, comma separated (swapxy,invx,invy) or none" "none")
                   fi
                   save_conf
                   exec > >(tee -a "$LOG") 2>&1
                   command -v wlr-randr >/dev/null || install_pkgs wlr-randr
                   write_boot_config; write_kiosk
                   echo "Reboot to apply: sudo reboot" ;;
  --psu)           preflight; load_conf
                   PSU_5A=""; ask_psu; save_conf
                   exec > >(tee -a "$LOG") 2>&1; write_psu_limit
                   echo "Reboot to apply: sudo reboot" ;;
  --voice)         setup_voice "${2:-}" ;;
  --voice-key)     load_conf; show_voice_key ;;
  -h|--help)       sed -n '2,39p' "${BASH_SOURCE[0]}" ;;
  *)               die "Unknown option '$1'. Use --help." ;;
esac
