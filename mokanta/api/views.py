# api/views.py
from django.http import JsonResponse
from mokanta_app.services.audio_engine import play_midi
from mokanta_app.services.midi_parser import parse_midi
import os

def play_song(request, filename):
    file_path = f"audio_files/{filename}"
    parsed = parse_midi(file_path)
    audio_file = play_midi(file_path)

    # dahil nasa root yung output.wav, gawin natin relative URL
    audio_url = f"/{audio_file}"   # magiging /output.wav

    return JsonResponse({
        "status": "playing",
        "audio": audio_url,
        "lyrics": parsed['lyrics']
    })
