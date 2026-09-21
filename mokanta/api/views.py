# api/views.py
from django.http import JsonResponse
from mokanta_app.services.audio_engine import play_midi
from mokanta_app.services.midi_parser import parse_midi
import os
from django.conf import settings

def play_song(request, filename):
    # tamang path: audio_files/<filename>
    file_path = os.path.join(settings.MEDIA_ROOT, filename)

    parsed = parse_midi(file_path)
    audio_file = play_midi(file_path)  # returns "output.wav"

    # serve via /media/output.wav
    audio_url = f"/media/{audio_file}"

    print(f"file_path: {file_path}\naudio_url: {audio_url}")

    return JsonResponse({
        "status": "playing",
        "audio": audio_url,
        "lyrics": parsed['lyrics']
    })
