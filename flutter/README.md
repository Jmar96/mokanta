# Mokanta Flutter client

This is a standalone Flutter UI in `flutter/`. It uses the existing Django playback and queue endpoints; it does not change or need to be merged into the Django project.

## Project Structure

```text
flutter/
├── lib/
│   ├── main.dart
│   ├── models/
│   │   ├── lyric_line.dart
│   │   ├── playback.dart
│   │   ├── queue_entry.dart
│   │   └── song.dart
│   ├── services/
│   │   └── karaoke_api.dart
│   └── widgets/
│       ├── catalog_tab.dart
│       ├── login_tab.dart
│       └── player_tab.dart
├── test/
│   ├── karaoke_api_test.dart
│   └── widget_test.dart
├── android/              # Android app and Gradle configuration
├── ios/                  # iOS app and Xcode project
├── web/                  # Web entry point and assets
├── windows/              # Windows app runner
├── analysis_options.yaml
├── pubspec.yaml           # Dependencies and Flutter package metadata
└── README.md
```

## Run

Please check the directory of fluidsynth and ffmpeg in `audio_engine.py`.

This client targets Android. The default URL (`10.0.2.2`) works only on the Android emulator. A physical phone must use the development computer's LAN IP; the app's URL is compiled in, so pass it when launching or building the app.

On the development computer, start Django from the repository's `mokanta/` directory and bind it to its LAN IP:

```powershell
python manage.py runserver 192.168.0.236:8000
```

For a physical phone on the same Wi-Fi network, run the Flutter app with that LAN URL:

```powershell
flutter devices
flutter run -d <phone-device-id> --dart-define=MOKANTA_API_BASE_URL=http://192.168.0.236:8000
```

If you install the app as an APK instead of using `flutter run`, build and install an APK with the same URL:

```powershell
flutter build apk --release --dart-define=MOKANTA_API_BASE_URL=http://192.168.0.236:8000
adb install -r build\app\outputs\flutter-apk\app-release.apk
```

To check connectivity before opening the app, visit `http://192.168.0.236:8000/mokanta_app/login/` in the phone's browser. If it does not load, make sure the phone and computer are on the same non-guest Wi-Fi network, allow inbound TCP port 8000 for Python/Django in Windows Defender Firewall on the Private network, and check that the computer still has the IP used in the URL. Do not disable the firewall.

For an Android emulator, use the emulator host alias instead:

```powershell
flutter pub get
flutter run -d android --dart-define=MOKANTA_API_BASE_URL=http://10.0.2.2:8000
```

The Android app allows HTTP for local development; use HTTPS for deployment.

## Song catalog

The app loads the Django song list from `/mokanta_app/songlist/` at startup and reads all pages of the rendered list. Django builds that list from its `midi_files/` directory when the Django process starts, so newly added MIDI/KAR files appear after Django restarts and the Flutter app reloads. The Flutter app does not keep a separate catalog or copy MIDI files.

## Included workflows

- Search the Django catalog, play a song directly, or reserve it under your Django username. The catalog greets the signed-in user.
- Sign in with a Django account or create one with a username, email, and password to access the protected song list.
- View the Django reservation queue, start queue playback, pause/resume, and skip to the next item.
- Render MIDI/KAR lyric events in sync with the generated audio, auto-scroll to the active line, and highlight the current syllable.
- Set the Django server URL with the `MOKANTA_API_BASE_URL` Dart define. The emulator uses `http://10.0.2.2:8000`; a physical phone uses the development computer's LAN IP.

The client signs in through Django's existing login form or creates an account through its registration form. It maintains its session and CSRF cookies while open, greets the user by username, and uses that username for reservations. The queue's finish-song POST uses Django's existing CSRF-protected endpoint.

## Playback troubleshooting

Audio is rendered on the Django host. If Django returns HTTP 500 with `FileNotFoundError` from `subprocess.run` in `audio_engine.py`, install FluidSynth on that host and update its `FLUIDSYNTH_EXE` setting to the actual `fluidsynth.exe` path (or add its `bin` folder to the server process's `PATH`), then restart Django. Queue playback now leaves a song queued when the server fails to render it; tap **Next** to intentionally skip that song after fixing the server.

## Verify

```powershell
flutter analyze
flutter test
flutter build apk
```
