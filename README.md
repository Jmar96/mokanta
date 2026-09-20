# mokanta_prototype
web based karaoke project (prototype). for learning purposes.


mokanta/
├── manage.py
├── karaoke_player/           # Main project settings
│   ├── __init__.py
│   ├── settings.py           # Django + FluidSynth config
│   ├── urls.py               # Route definitions
│   ├── wsgi.py
│   └── asgi.py               # For WebSocket lyrics sync
│
├── midi_app/                 # Core app for MIDI handling
│   ├── __init__.py
│   ├── models.py             # Song metadata, lyrics, etc.
│   ├── views.py              # Upload, play, stop endpoints
│   ├── urls.py
│   ├── services/
│   │   ├── midi_parser.py    # Parse MIDI + lyrics meta events
│   │   ├── audio_engine.py   # FluidSynth audio generation
│   │   └── lyrics_sync.py    # Lyrics timing + WebSocket push
│   ├── templates/
│   │   └── player.html       # Frontend UI (lyrics + controls)
│   ├── static/
│   │   ├── css/
│   │   ├── js/
│   │   └── images/
│   └── admin.py
│
├── api/                      # REST endpoints for playback control
│   ├── __init__.py
│   ├── views.py              # JSON responses for play/pause/stop
│   ├── urls.py
│   └── serializers.py
│
├── websocket_app/            # Real-time lyrics sync
│   ├── consumers.py          # Handles lyrics WebSocket events
│   ├── routing.py
│   └── __init__.py
│
├── requirements.txt          # Dependencies (Django, mido, fluidsynth)
└── README.md