# api/views.py
from django.http import JsonResponse
from mokanta_app.services.audio_engine import play_midi
from mokanta_app.services.midi_parser import parse_midi
import os
from django.conf import settings
from mokanta_app.database import reserve_Song

def play_song(request, filename):
    file_path = os.path.join(settings.MEDIA_ROOT, "..", "midi_files", filename)
    parsed = parse_midi(file_path)
    audio_file = play_midi(file_path)  # returns "output.wav"

    # Use MEDIA_URL para browser-friendly
    audio_url = settings.MEDIA_URL + audio_file   # /media/output.wav

    print(f"file_path: {file_path}\naudio_url: {audio_url}")

    return JsonResponse({
        "status": "playing",
        "audio": audio_url,
        "lyrics": parsed['lyrics']
    })

def reserve_song(request, songNumber, fileName, userName):
    # print(f"**Reserved by: {userName} | {songNumber} : {fileName}")
    try:
        reserve_Song(songNumber, fileName, userName)
        
        return JsonResponse({
            "status": "success",
            "message": f"{songNumber} reserved"
        })
    except Exception as e:
        print(f"(reserve_song) Error: \n{e}")
        return JsonResponse({
            "status": "error",
            "message": f"{e}"
        })

    
