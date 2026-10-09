# 🎤 Mokanta

A combined **web-based and mobile karaoke system**. Mokanta plays MIDI/KAR songs with synchronized, syllable-by-syllable lyrics, lets singers search a song catalog and reserve songs in a queue, and runs both in the browser (Django) and on Android (Flutter).

The project started as a way to learn and experiment with MIDI playback, synchronized lyrics, WebSockets, and audio generation. The long-term plan is to grow it into a money-making product or a future source of income. For now, it is a **prototype for development and learning purposes**.

---

## Table of Contents

- [Features](#features)
- [How It Works](#how-it-works)
- [Technology Stack](#technology-stack)
- [Repository Structure](#repository-structure)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Usage](#usage)
  - [Browser (Web)](#browser-web)
  - [Mobile (Flutter / Android)](#mobile-flutter--android)
  - [Cleaning Old WAV Files](#cleaning-old-wav-files)
- [Configuration](#configuration)
- [Troubleshooting](#troubleshooting)
- [Roadmap](#roadmap)
- [Documentation](#documentation)
- [Resources](#resources)
- [Disclaimer](#disclaimer)

---

## Features

**Playback and lyrics**
- MIDI/KAR file playback
- Real-time lyrics synchronization with progressive syllable highlighting
- WebSocket-based live lyric updates
- FluidSynth audio rendering (MIDI → WAV), with ffmpeg post-processing
- Simple karaoke player interface

**Catalog and queue**
- Searchable, paginated song list
- Reserve songs under your account and play the reservation queue in order
- Pause/resume and skip to the next song

**Accounts**
- Register, log in, and log out (Django authentication)
- Song list and player pages are protected, so you must sign in first

**Platforms and API**
- REST API for playback controls (play, pause, stop, status)
- Web client (Django templates) and Android client (Flutter) that share the same Django backend

---

## How It Works

```text
 ┌────────────────────┐        ┌────────────────────┐
 │  Browser (HTML/JS) │        │  Android (Flutter) │
 └─────────┬──────────┘        └─────────┬──────────┘
           │   HTTP / REST / WebSocket   │
           └──────────────┬──────────────┘
                          ▼
              ┌───────────────────────┐
              │   Django (Mokanta)    │
              │  views · api · Channels│
              └───┬───────────────┬───┘
                  │               │
        parse MIDI/KAR        render audio
        (Mido, lyrics)     (FluidSynth + ffmpeg)
                  │               │
           midi_files/          media/ (.wav)
```

1. Songs (`.mid` / `.kar`) live in the `midi_files/` folder. Django builds the song catalog from this folder **when the server starts**.
2. When a song is played, the MIDI is parsed with Mido to extract notes and lyric events.
3. FluidSynth renders the MIDI to a `.wav` file in `media/` using a SoundFont, and ffmpeg handles mixing/volume as needed.
4. The generated audio is played in the browser or the Flutter app while lyric events are kept in sync with playback.
5. Old `.wav` files are temporary and can be removed by the cleanup command.

The Flutter app is a standalone client. It talks to the existing Django endpoints and does not keep its own catalog or copy of the MIDI files.

---

## Technology Stack

| Area | Tools |
|------|-------|
| Backend | Python, Django, Django Channels |
| Real-time | WebSockets |
| MIDI parsing | Mido |
| Audio rendering | FluidSynth, ffmpeg |
| Web frontend | HTML, CSS, JavaScript |
| Mobile frontend | Flutter (Dart), Android |
| Database | SQLite (development) |

---

## Repository Structure

```text
mokanta/                       # repository root
├── mokanta/                   # Django project (see its own README)
│   ├── manage.py
│   ├── mokanta/               # settings, urls, wsgi, asgi
│   ├── mokanta_app/           # core app: models, views, templates, services
│   │   ├── services/          # midi_parser, audio_engine, lyrics_sync
│   │   ├── templates/         # base_template, song_list02, player
│   │   ├── management/commands/cleanup_old_wavs.py
│   │   └── database.py        # song list, reserved songs (CRUD helpers)
│   ├── api/                   # playback-control REST API
│   ├── websocket_app/         # WebSocket consumers and routing
│   ├── midi_files/            # .mid and .kar files
│   ├── media/                 # generated .wav files (temporary)
│   └── requirements.txt
│
├── flutter/                   # Flutter Android client (see its own README)
│   ├── lib/                   # models, services, widgets
│   ├── test/
│   └── pubspec.yaml
│
└── README.md                  # this file
```

---

## Prerequisites

Install these before running the project:

- **Python 3** and `pip`
- **FluidSynth**: [download releases](https://github.com/FluidSynth/fluidsynth/releases). Extract `fluidsynth.exe` into a folder (e.g. `C:\fluidsynth\bin`), add that folder to your `PATH`, restart your terminal/VS Code, then verify:
  ```bash
  fluidsynth --version
  ```
- **A SoundFont (.sf2)**, such as [GeneralUser GS](https://schristiancollins.com/generaluser.php)
- **ffmpeg**: [official download page](https://ffmpeg.org/download.html). Make sure `ffmpeg` runs from the command line.
- **MIDI/KAR files**: place them in `mokanta/midi_files/`. A source of free files: [wolmartkaraokemidifiles](https://wolmartkaraokemidifiles.blogspot.com/)

For the mobile app, also install:

- **Flutter SDK** and **Android Studio** (needed for the Android emulator)
- **VS Code** with the Flutter extension (optional but recommended)

---

## Installation

```bash
git clone https://github.com/yourusername/mokanta.git
cd mokanta

pip install -r requirements.txt
```

Then set up the database from the Django project folder:

```bash
cd mokanta
python manage.py makemigrations mokanta_app
python manage.py migrate
python manage.py createsuperuser     # optional, for /admin/
```

Finally, point the project to your tools. Open `mokanta_app/services/audio_engine.py` (and `settings.py` if applicable) and update the paths to `fluidsynth.exe`, `ffmpeg`, and your SoundFont file(s) so they match your machine.

---

## Usage

### Browser (Web)

1. Open a terminal and find your computer's IP address:
   ```bash
   ipconfig
   ```
   Copy the **IPv4 Address** (for example, `192.168.0.236`).

2. Start the Django server using that IP:
   ```bash
   cd mokanta
   python manage.py runserver 192.168.0.236:8000
   ```

3. (Optional) In a **new terminal**, run the cleaner that deletes old `.wav` files:
   ```bash
   cd mokanta
   python manage.py cleanup_old_wavs --loop
   ```

4. Open your browser and go to:
   ```
   http://192.168.0.236:8000/mokanta_app/karaoke/
   ```
   Register or log in, search for a song, reserve it, and start singing.

> Because the server binds to your LAN IP, other devices on the same Wi-Fi network can open the same URL.

### Mobile (Flutter / Android)

1. In VS Code, press `Ctrl+Shift+P`, type **Flutter: Launch Emulator**, and choose your preferred device. Wait for it to open (Android Studio must be installed).

2. Make sure Django is running (see the browser steps above).

3. Open a new terminal and run the app:
   ```bash
   cd flutter
   flutter pub get
   flutter run --dart-define=MOKANTA_API_BASE_URL=http://192.168.0.236:8000
   ```

**Which URL should I use?**

| Where the app runs | `MOKANTA_API_BASE_URL` |
|--------------------|------------------------|
| Android emulator | `http://10.0.2.2:8000` |
| Physical Android phone (same Wi-Fi) | `http://<your-computer-LAN-IP>:8000` |

For a physical phone, the URL is compiled into the app, so pass it when running or building. To build an APK:

```bash
flutter build apk --release --dart-define=MOKANTA_API_BASE_URL=http://192.168.0.236:8000
adb install -r build\app\outputs\flutter-apk\app-release.apk
```

See [`flutter/README.md`](flutter/README.md) for the full mobile guide.

### Cleaning Old WAV Files

Generated `.wav` files in `media/` are temporary. The cleanup command has three modes:

```bash
python manage.py cleanup_old_wavs                          # run once, delete old files, exit
python manage.py cleanup_old_wavs --loop                   # check every hour, keep running
python manage.py cleanup_old_wavs --max-age-minutes 30     # custom age threshold
```

---

## Configuration

| Setting | Where | Notes |
|---------|-------|-------|
| FluidSynth path | `audio_engine.py` / `FLUIDSYNTH_EXE` | Full path to `fluidsynth.exe`, or add its folder to `PATH` |
| ffmpeg path | `audio_engine.py` | Must be reachable by the Django process |
| SoundFont file(s) | `audio_engine.py` | Path to your `.sf2` file(s) |
| Server address | `runserver` argument | Use your LAN IP so phones can connect |
| Mobile API URL | `--dart-define=MOKANTA_API_BASE_URL=...` | Compiled into the Flutter app |

---

## Troubleshooting

**The phone can't reach the server.**
- Open `http://<your-IP>:8000/mokanta_app/login/` in the phone's browser first. If it doesn't load, the app won't either.
- Make sure the phone and computer are on the same, non-guest Wi-Fi network.
- Allow inbound TCP port 8000 for Python in Windows Defender Firewall (Private network). Don't turn the firewall off.
- Check that your computer's IP hasn't changed since you started the server.

**HTTP 500 / `FileNotFoundError` when playing a song.**
FluidSynth (or ffmpeg) can't be found by the Django process. Install it, update the path in `audio_engine.py` (or add its `bin` folder to `PATH`), then restart Django.

**A new MIDI/KAR file doesn't show up.**
The catalog is built when Django starts. Restart the server, then reload the page or the app.

**No sound or silent playback.**
Check that the SoundFont path is correct and that the `.wav` file was actually created in `media/`.

**The `.wav` folder keeps growing.**
Run the cleanup command (see above).

---

## Roadmap

Current status: **prototype**. Ideas for where it could go:

- [ ] Production-ready deployment (HTTPS, a production database, proper static/media hosting)
- [ ] Background video support in the player
- [ ] Scoring after each song
- [ ] iOS support for the Flutter client
- [ ] Licensed song catalog (required before any commercial use)
- [ ] Monetization options (subscriptions, premium features, venue/bar licensing)

---

## Documentation

Each part of the project has its own README with more details:

- **Django backend / web:** [`mokanta/README.md`](mokanta/README.md)
- **Flutter mobile client:** [`flutter/README.md`](flutter/README.md)

---

## Resources

- MIDI/KAR files: https://wolmartkaraokemidifiles.blogspot.com/
- GeneralUser GS SoundFont: https://schristiancollins.com/generaluser.php
- FluidSynth releases: https://github.com/FluidSynth/fluidsynth/releases
- ffmpeg: https://ffmpeg.org/download.html
- ffmpeg setup tutorial: https://www.youtube.com/watch?v=K7znsMo_48I
- Soundfont collection from FB post: https://www.mediafire.com/folder/vkxpiquo5m725/Soundfont+Collection?fbclid=IwZXh0bgNhZW0CMTAAcGRvZgFicmlkETF3RTdVRDBwOG5GTUM1WHpPc3J0YwZhcHBfaWQQMjIyMDM5MTc4ODIwMDg5MgABHgtkkRC3nsrvAyaPNh-xc6VGi6Ddl5I9tlYTpW3qJ51vzeTCeUXnXnD3j03M_aem_ya2KvrXsEVtekPk9W_Le_w
- Download `Dream_SAM2634_ver_2.1.sf2` here -> https://mega.nz/file/my5l0IgA#7dzN-tL_Kc7PjOtikY-RAXmebee6NwSMdpPTjb2Rv0w

---

## Disclaimer

Mokanta is a prototype created for educational and development purposes and is **not intended for production use yet**. Karaoke songs are usually copyrighted. Before turning this project into a commercial product, make sure you have the proper music and lyrics licenses for any songs you distribute or play publicly.


---
## TODO

#### MOBILE & WEB
- [DONE] WAV Auto delete once done playing/singing
- [DONE] add loggers to detect successes and errors
- [DONE] there's a midi files that have too long silence at the end, cut it if there's 15 seconds silence at the end of the song.

#### MOBILE
- 

#### WEB
- [DONE] Disable buttons if processing or status is loading
- [DONE] once there's reserved song automatically play it or check every 3 seconds if there's reserved songs, play if there is
- [DONE] Disable next button if there's no more reserved songs.
- [DONE] Add stop button, 
- add backgound music for the score
- [DONE] adjust score 70 is the lowest
- [DONE] Web Demo Player allows one active player page across tabs and devices; other attempts are redirected to an unavailable message. Locks release on close or expire after missed heartbeats.


### Bugs:
- web demo | after clicking the next button and there's no reserved songs and Pause and Resume is clicked, it suddenly played the previous song (maybe need to add Stop Button), don't know exactly what happen as it suddenly happen.
- some lyrics are doubled/tripled (maybe it's the midi file)
