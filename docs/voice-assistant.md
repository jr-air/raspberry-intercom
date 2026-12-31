# Voice assistant: wake word, Whisper, OpenAI and Piper

Any panel can also be a voice assistant. Say the wake word ("Okay Nabu" by default), then ask a question or give a command. Home Assistant turns the speech into text, OpenAI answers it or controls your devices, and the panel speaks the reply.

## How it works

```
 Panel (Raspberry Pi 5)                          Hub (Home Assistant)
 ┌────────────────────────────────┐              ┌──────────────────────────────────┐
 │ USB mic → echo cancel (ec_source)│  speech    │ Whisper app   speech → text      │
 │   → Linux Voice Assistant        │──────────► │ OpenAI        answers / controls │
 │       microWakeWord: "Okay Nabu" │  reply     │               your devices       │
 │   ← speaker (ec_sink) ←──────────│◄────────── │ Piper app     text → speech      │
 │ call guard: mutes the wake word  │  ESPHome   │ Assist pipeline "Intercom"       │
 │ during intercom calls            │  API 6053  │                                  │
 └────────────────────────────────┘              └──────────────────────────────────┘
```

- **[Linux Voice Assistant](https://github.com/OHF-Voice/linux-voice-assistant)** (LVA, from the Open Home Foundation) runs on the panel. Home Assistant sees it as an ESPHome voice device, like the Home Assistant Voice Preview Edition.
- **microWakeWord** runs inside LVA on the panel. Nothing leaves the panel until it hears the wake word.
- **Whisper** (speech to text) and **Piper** (text to speech) run as apps on the hub.
- **OpenAI** is the conversation agent. It answers general questions, and it controls the devices you expose to Assist.

The panel's mic and speaker are shared with the intercom, through the same echo-cancelled devices that baresip uses:

- The echo canceller removes the assistant's own voice from the mic, so the stop word ("stop") works while it is talking.
- While the panel is in an intercom call, a small helper (the call guard) mutes the wake word. It unmutes it when the call ends.
- When a panel's do-not-disturb switch is on, the wake word is muted too (package `intercom_voice.yaml`).

## What you need

- **An OpenAI API key** with billing enabled. This is separate from a ChatGPT subscription. In the OpenAI portal, set a monthly usage limit. Short voice requests to a small model cost very little.
- **The hub** runs Whisper and Piper. On a Raspberry Pi 5 hub, use a small Whisper model (see Part A). Expect about 2 to 4 seconds from the end of your sentence to the reply.
- **Each panel** must already work as an intercom: audio set up (`intercom-room-setup --status` shows "Echo-cancel setup: done").
- **Installer v2.21 or later** on each panel.

## Part A: Home Assistant (once)

### A1. Whisper (speech to text)

1. **Settings > Apps > App store**, search for **Whisper**, then **Install**.
2. On the **Configuration** tab:
   - **Language:** `en`.
   - **Model:** `base-int8` is a good start on a Pi 5 hub. `tiny-int8` is faster but makes more mistakes. `small-int8` is more accurate but slower. On a faster hub (mini PC), use a larger model.
3. **Start** the app, and turn on **Start on boot** and **Watchdog**.
4. Home Assistant discovers it under **Settings > Devices & services** as **Wyoming Protocol**. Select **Add**.

### A2. Piper (text to speech)

1. **Settings > Apps > App store**, search for **Piper**, then **Install**.
2. On the **Configuration** tab, pick a **Voice**, for example `en_US-lessac-medium`. You can try other voices later in the assistant settings.
3. **Start** the app, with **Start on boot** and **Watchdog** on.
4. Add the discovered **Wyoming Protocol** device as before.

### A3. OpenAI (conversation agent)

1. **Settings > Devices & services > Add integration**, search for **OpenAI**, and paste your API key.
2. The integration adds a conversation agent. Open it (**Configure** or **Reconfigure** on the agent) and set:
   - **Instructions.** Keep answers short, because they are spoken. For example:
     ```
     You are the voice assistant of our home intercom. Answer in one or two short
     sentences, without lists or markdown, because your answer is spoken aloud.
     The current time is {{ now().strftime('%-I:%M %p on %A, %B %-d') }}.
     ```
   - **AI tools: Device control.** This lets it control the entities you expose to Assist (step A4). Don't choose **Home Assistant** (full access) for a voice assistant; it only works for administrators, not voice satellites.
   - **Recommended model settings** can stay on. Turn them off to choose a different model.

### A4. Expose devices

**Settings > Voice assistants > Expose.** Expose only what you want to control by voice: lights, switches, covers, thermostats and so on. OpenAI can see and control exposed entities only.

### A5. Create the "Intercom" assistant

**Settings > Voice assistants > Add assistant:**

| Setting | Value |
| --- | --- |
| Name | Intercom |
| Language | English |
| Conversation agent | OpenAI Conversation (your agent from A3) |
| Prefer handling commands locally | On. Simple commands ("turn on the kitchen light") are handled by Home Assistant right away, and everything else goes to OpenAI. Faster and cheaper. |
| Speech-to-text | faster-whisper (the Whisper app) |
| Text-to-speech | piper, with the voice you like |
| Wake word | Leave it unset: the panels detect the wake word themselves. |

To use it everywhere, open the assistant list's **⋮** menu and make **Intercom** the preferred assistant. Otherwise, you choose it per panel in Part B.

### A6. Do-not-disturb mutes the wake word

Copy [`home-assistant/packages/intercom_voice.yaml`](../home-assistant/packages/intercom_voice.yaml) to your `packages` folder (next to `intercom.yaml`) and restart Home Assistant. If you rename a panel's voice device, change its switch in the list at the top of the file.

## Part B: each panel

1. Update the installer:
   ```bash
   cd ~/raspberry-intercom && git pull
   intercom-room-setup --update
   ```
2. Add the voice assistant:
   ```bash
   intercom-room-setup --voice
   ```
   It downloads and builds Linux Voice Assistant (a few minutes the first time), then asks:
   - **Wake word:** `okay_nabu` by default. Built-in: `okay_nabu`, `hey_jarvis`, `hey_mycroft`, `alexa`, `okay_computer`, `hey_home_assistant`, `hey_luna`, `hey_morgan`, `choo_choo_homie`. You can change it later in Home Assistant.
   - **Name in Home Assistant:** `<hostname> voice` by default, for example `intercom-gameroom voice`. Keep this form, so that `intercom_voice.yaml` finds its Mute switch.

   At the end, it shows the **encryption key** that Home Assistant asks for. Show it again with `intercom-room-setup --voice-key`.
3. In Home Assistant, **Settings > Devices & services**. The panel appears as a discovered **ESPHome** device named `lva-` plus its MAC address, for example `lva-2ccf67a1b2c3`, not by its name. `intercom-room-setup --voice-key` (and `--status`) on the panel shows which one is yours. Select **Add** on that card and paste the panel's encryption key. Once added, it takes the panel's name (`intercom-gameroom voice`).
   - If it isn't discovered, choose **Add integration > ESPHome**, then enter the panel's IP address and port `6053`.
4. Open the new device's page. Set **Assistant** to **Intercom** (if it isn't your preferred assistant). You can also change **Wake Word 1** here, and add a **Wake Word 2**.
5. Test: say "Okay Nabu", wait for the chime, then try:
   - "What time is it?" (answered by Home Assistant)
   - "Turn on the kitchen light." (an exposed entity)
   - "How far away is the moon?" (answered by OpenAI)
   - "Set a timer for two minutes." (the timer rings on the panel; say "stop" to end it)

## Wake words

- **Built-in models** are listed above. Choose one with **Wake Word 1** on the device page; the change applies at once.
- **Sensitivity:** each wake word has a **Wake Word 1 Sensitivity** setting on the device page. It is a threshold: raise it (towards 0.95) if the assistant wakes up by itself, from the TV say; lower it if it often misses you.
- **Custom microWakeWord models:** a model is a `.tflite` file plus a `.json` file with the same name. Copy both to the panel:
  ```bash
  scp my_word.tflite my_word.json pi@intercom-gameroom.local:linux-voice-assistant/wakewords/custom/microwakeword/
  ssh pi@intercom-gameroom.local 'systemctl --user restart intercom-voice'
  ```
  It then appears in the **Wake Word** list in Home Assistant. To make it the panel's default, run `intercom-room-setup --voice` again and enter its name (`my_word`).
- **Models shared from Home Assistant:** microWakeWord models in Home Assistant's `custom_wake_words` folder are offered on every panel as "Download from HA - ...".

## Using the panels' voice from automations

Each voice device also adds an **Assist satellite** and a **media player** in Home Assistant. They give you another way to make announcements, with the panel's chime and its echo cancellation:

```yaml
- action: assist_satellite.announce
  target:
    entity_id: assist_satellite.intercom_gameroom_voice_assist_satellite   # check the name on the device page
  data:
    message: "Dinner is ready"
```

`assist_satellite.start_conversation` speaks a question and then listens for the answer, without the wake word.

`script.intercom_announce` (Browser Mod, in `intercom_browser_mod.yaml`) keeps working too; it also skips panels in a call or in do-not-disturb.

## Volume

The assistant plays through the same echo-cancelled speaker as the intercom, so the panel's volume (and the Amp4 Pro limit) applies to both. Its own **Media Player** volume on the device page sets the assistant's level relative to the intercom.

## Updating, changing and removing

| Task | Command |
| --- | --- |
| Update Linux Voice Assistant to its latest release | `intercom-room-setup --voice` (keeps your answers as defaults) |
| Stay on one version | Set `VOICE_LVA_REF=v2.2.1` (for example) in `~/.config/intercom-room.conf`, then run `--voice` |
| Change the wake word or name | `intercom-room-setup --voice` |
| Turn it off | `intercom-room-setup --voice off`, then delete the device from the ESPHome integration |
| After cloning an SD card | `intercom-room-setup --reconfigure` gives the voice device a new name and key; add it in Home Assistant again |

## Troubleshooting

| Problem | Check |
| --- | --- |
| Status | `intercom-room-setup --status` (the line `voice`) |
| Logs | `journalctl --user-unit intercom-voice -n 50` and `journalctl --user-unit intercom-voice-callguard -n 20` |
| Not discovered in Home Assistant | Add it by hand (ESPHome, panel IP, port 6053). The hub and panel must be on the same network. |
| "Invalid encryption key" | Copy it again with `intercom-room-setup --voice-key`. |
| Wakes up but no answer | **Settings > Voice assistants > Intercom > ⋮ > Debug** shows each step: what Whisper heard, what OpenAI answered, and any error. |
| It heard the wrong words | Speak after the chime. Try a larger Whisper model, or choose **OpenAI** as the speech-to-text engine in the assistant (more accurate, but your audio then goes to OpenAI). |
| Slow replies | Turn on **Prefer handling commands locally**, use a smaller Whisper model, or keep the OpenAI model on the recommended (fast) one. |
| "I can't control that" | Expose the entity to Assist (A4), and check that the agent has **Device control**. |
| Wake word doesn't work during a call | Intended: the call guard mutes it while the panel is in a call. |
| Wake word never works | Is the device's **Mute** switch on? Is do-not-disturb on for that panel? Test the mic: `intercom-room-setup --status` should show `ec_source` as the default mic. |
