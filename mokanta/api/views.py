# api/views.py
from django.http import JsonResponse
from mokanta_app.services.audio_engine import play_midi
from mokanta_app.services.midi_parser import parse_midi

def play_song(request, filename):
    file_path = f"audio_files/{filename}"
    parsed = parse_midi(file_path)
    audio_file = play_midi(file_path, soundfont="GeneralUser.sf2")
    return JsonResponse({"status": "playing", "audio": audio_file, "lyrics": parsed['lyrics']})
