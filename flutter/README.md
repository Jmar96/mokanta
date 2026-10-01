# Mokanta Flutter client

This is a standalone Flutter UI in `flutter/`. It uses the existing Django playback and queue endpoints; it does not change or need to be merged into the Django project.

## Run

Please check the directory of fluidsynth and ffmpeg in `audio_engine.py`.

This client targets Android. Start Django from the repository's `mokanta/` directory, then run it on an Android emulator:

```powershell
flutter pub get
flutter run -d android
```

The default Django URL is `http://10.0.2.2:8000`, the Android emulator's host alias for services running on the development computer. For a physical device, set `MOKANTA_API_BASE_URL` to the computer's LAN address and bind Django to that interface:

```powershell
flutter run -d android --dart-define=MOKANTA_API_BASE_URL=http://192.168.0.236:8000
```

The Android app allows HTTP for local development; use HTTPS for deployment.

## Song catalog

The app loads the Django song list from `/mokanta_app/songlist/` at startup and reads all pages of the rendered list. Django builds that list from its `midi_files/` directory when the Django process starts, so newly added MIDI/KAR files appear after Django restarts and the Flutter app reloads. The Flutter app does not keep a separate catalog or copy MIDI files.

## Included workflows

- Search the Django catalog, play a song directly, or reserve it under your Django username. The catalog greets the signed-in user.
- Sign in with a Django account or create one with a username, email, and password to access the protected song list.
- View the Django reservation queue, start queue playback, pause/resume, and skip to the next item.
- Render MIDI/KAR lyric events in sync with the generated audio, auto-scroll to the active line, and highlight the current syllable.
- Set the Django server URL with the `MOKANTA_API_BASE_URL` Dart define. The Android emulator default is `http://10.0.2.2:8000`.

The client signs in through Django's existing login form or creates an account through its registration form. It maintains its session and CSRF cookies while open, greets the user by username, and uses that username for reservations. The queue's finish-song POST uses Django's existing CSRF-protected endpoint.

## Playback troubleshooting

Audio is rendered on the Django host. If Django returns HTTP 500 with `FileNotFoundError` from `subprocess.run` in `audio_engine.py`, install FluidSynth on that host and update its `FLUIDSYNTH_EXE` setting to the actual `fluidsynth.exe` path (or add its `bin` folder to the server process's `PATH`), then restart Django. Queue playback now leaves a song queued when the server fails to render it; tap **Next** to intentionally skip that song after fixing the server.

## Verify

```powershell
flutter analyze
flutter test
flutter build apk
```
