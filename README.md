# Mokanta

A web-based karaoke system built with Django. This project is intended for learning purposes and experimentation with MIDI playback, synchronized lyrics, WebSockets, and audio generation.

## Features

- MIDI file playback
- Real-time lyrics synchronization
- WebSocket-based live lyric updates
- REST API for playback controls
- FluidSynth audio rendering
- Simple karaoke player interface

## Project Structure

```text
mokanta/
├── manage.py
├── mokanta/              # Main project configuration
│   ├── __init__.py
│   ├── settings.py              # Django + FluidSynth settings
│   ├── urls.py                  # Main URL routing
│   ├── wsgi.py
│   └── asgi.py                  # ASGI configuration for WebSockets
│
├── mokanta_app/                 # Core MIDI processing application
│   ├── __init__.py
│   ├── models.py                # Song metadata, lyrics, and data models
│   ├── views.py                 # Upload and playback endpoints
│   ├── urls.py
│   ├── services/
│   │   ├── midi_parser.py       # MIDI and lyric event parsing
│   │   ├── audio_engine.py      # Audio generation using FluidSynth
│   │   └── lyrics_sync.py       # Lyrics timing and synchronization
│   │
│   ├── templates/
│   │   ├── base_template.html   # base template
│   │   ├── song_list02.html     # song list page
│   │   └── player.html          # Karaoke player UI
│   │
│   ├── static/
│   │   ├── css/
│   │   ├── js/
│   │   └── images/
│   │
│   ├── management/
│   │   └── commands             #
│   │       └── cleanup_old_wavs.py   # Tool to delete the .wav files
│   │
│   └── database.py              # use to store song list, reserved songs, etc (crud functionality here)
│   │
│   └── admin.py
│
├── api/                         # Playback control REST API (Example API Call: http://127.0.0.1:8000/api/play/Cueshe%20-%2024%20Hours.mid/)
│   ├── __init__.py
│   ├── views.py                 # Play, pause, stop, and status endpoints
│   ├── urls.py
│   └── serializers.py
│
├── websocket_app/               # Real-time lyric synchronization
│   ├── consumers.py             # WebSocket event handlers
│   ├── routing.py
│   └── __init__.py
│
├── midi_files/                 # all .mid and .kar are stored here
│
├── media/                      # all created .wav files (temp files), all .wav files is the one that will played on the player
│
├── requirements.txt            # Project dependencies
└── README.md                   #THIS
```

## Technology Stack

- Python
- Django
- Django Channels
- WebSockets
- MIDI (Mido)
- FluidSynth
- HTML, CSS, JavaScript

## Installation

```bash
git clone https://github.com/yourusername/mokanta.git
cd mokanta

pip install -r requirements.txt

python manage.py runserver
```

## Future Improvements

- Playlist support
- Song library management
- Multiple SoundFont support
- Pitch and tempo controls
- User authentication
- Karaoke scoring system
- Mobile-friendly interface

## Disclaimer

This project is a prototype created for educational and learning purposes. It is not intended for production use.


## MID/KAR Links

https://wolmartkaraokemidifiles.blogspot.com/


## Download fluidsynth (Official page: https://schristiancollins.com/generaluser.php)

Download releases here: https://github.com/FluidSynth/fluidsynth/releases

Extract mo yung fluidsynth.exe at ilagay sa isang folder (hal. C:\fluidsynth\bin).

Open System Environment Variables → Edit PATH.

Add: C:\fluidsynth\bin

Restart terminal/VSCode para ma‑refresh.

Test sa command line
```
fluidsynth --version
```
i-update ang fluidsynth_exe path variable sa audio_engine.py

## Download ffmpeg (Official page: https://ffmpeg.org/download.html)

Watch this tutorial on youtube on how to setup ffmpeg -> https://www.youtube.com/watch?v=K7znsMo_48I


## To run .wav files cleaner

Open a separate terminal and run the following commands.

Run once (checks now, deletes old wav files, exits):
```
python manage.py cleanup_old_wavs
```
Run continuously (checks every hour, forever — good for a long-running
process/terminal window, no external scheduler needed):
```
python manage.py cleanup_old_wavs --loop
```
Change the age threshold (e.g. delete anything older than 30 minutes):
```
python manage.py cleanup_old_wavs --max-age-minutes 30
```



## To run migrations
```
python manage.py makemigrations mokanta_app
python manage.py migrate
python manage.py createsuperuser     # optional, for /admin/
python manage.py runserver
```


## 📋 TODO List

#### API & Backend Development
- [x] Add API to prepare for Flutter app (Currently working without REST)
- [ ] Implement **auto-delete** feature for songs once they are done playing/singing

#### Song Queue Management
- [ ] Add option to **clear all** reserved songs (Web & Flutter)
- [ ] Add option to **unreserve** individual songs (Web & Flutter)
- [ ] Display all reserved songs (Web). Fix the div for reserved_songs.

#### UI/UX Design
- [ ] Redesign the web interface to align seamlessly with the **Flutter app design** (will do next :D)

#### Future Scope
- [ ] Think a way to pass/send the wav file and lyrics(json data) to flutter own storage so it won't stream anymore while playing karaoke. Delete the wav and lyrics after playing.
- [ ] Option to download the songs.
