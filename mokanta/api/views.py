# api/views.py
from django.http import JsonResponse
from mokanta_app.services.audio_engine import play_midi
from mokanta_app.services.midi_parser import parse_midi
import os
import re
from pathlib import Path
from django.conf import settings
from mokanta_app.database import reserve_Song
from django.views.decorators.http import require_POST
from mokanta_app.database import reserve_Song, get_reserved_songs, remove_finished_song

GENERATED_WAV_FILENAME = re.compile(r"(?:boosted|output)_\d{8}_\d{6}_[0-9a-f]{6}\.wav")


@require_POST
def reserve_demo_song(request, songNumber, fileName):
    nickname = request.session.get("demo_nickname")
    if not nickname:
        return JsonResponse(
            {"status": "error", "message": "Enter a nickname before reserving a song."},
            status=401,
        )

    reserve_Song(songNumber, fileName, nickname)
    return JsonResponse({
        "status": "success",
        "message": f"{songNumber} reserved by {nickname}",
    })


def play_song(request, filename):
    file_path = os.path.join(settings.MEDIA_ROOT, "..", "midi_files", filename)
    parsed = parse_midi(file_path)
    audio_file = play_midi(file_path)

    audio_url = settings.MEDIA_URL + audio_file

    print(f"file_path: {file_path}\naudio_url: {audio_url}")

    return JsonResponse({
        "status": "playing",
        "audio": audio_url,
        "audio_file": audio_file,
        "lyrics": parsed['lyrics']
    })


@require_POST
def delete_generated_audio(request):
    filename = request.POST.get("filename", "")
    if not GENERATED_WAV_FILENAME.fullmatch(filename):
        return JsonResponse({"status": "error", "message": "Invalid audio filename."}, status=400)

    audio_path = Path(settings.MEDIA_ROOT) / filename
    try:
        audio_path.unlink()
    except FileNotFoundError:
        return JsonResponse({"status": "not_found"})

    return JsonResponse({"status": "deleted"})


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

def _serialize_queue():
    return [
        {"number": num, "filename": fname, "user": user}
        for num, fname, user in get_reserved_songs()
    ]

def reserved_songs(request):
    return JsonResponse({"queue": _serialize_queue()})

@require_POST
def finish_song(request):
    remove_finished_song()
    return JsonResponse({"queue": _serialize_queue()})