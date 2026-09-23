import os
from django.shortcuts import render, HttpResponse
from django.conf import settings
from django.core.paginator import Paginator

# Create your views here.
def home(request):
    return HttpResponse("hello")

def mokanta_page(request):
    return render(request=request, template_name="player.html")

def player_view(request):
    return render(request, 'player.html')

def song_list(request):
    base_dir = os.path.join(settings.MIDI_URL)
    files = []

    # Scan directory
    for filename in os.listdir(base_dir):
        if filename.lower().endswith((".mid", ".kar")):
            full_path = os.path.join(base_dir, filename)
            created_time = os.path.getctime(full_path)
            files.append((created_time, filename))

    # Sort by date created then filename
    files.sort(key=lambda x: (x[0], x[1]))

    # Build a list of (number, filename) tuples instead of a dict,
    # since dicts don't paginate/filter cleanly
    song_items = [
        (f"{idx:05d}", filename)
        for idx, (_, filename) in enumerate(files, start=1)
    ]

    # print(f"SongList : {song_items}")

    # --- Search ---
    query = request.GET.get("q", "").strip()
    if query:
        song_items = [
            (num, name) for num, name in song_items
            if query.lower() in name.lower()
        ]

    # --- Pagination (100 per page) ---
    paginator = Paginator(song_items, 100)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    context = {
        "page_obj": page_obj,
        "query": query,
    }
    return render(request, "song_list.html", context)