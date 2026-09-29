# mokanta_app/views.py
import os
from django.shortcuts import render, HttpResponse
from django.conf import settings
from django.core.paginator import Paginator
from mokanta_app.database import get_song_list

# Create your views here.
def home(request):
    return HttpResponse("hello")

def mokanta_page(request):
    return render(request=request, template_name="player.html")

def player_view(request):
    return render(request, 'player.html')

def song_list(request):
    song_items = get_song_list()

    # print(f"\nSongList : \n{song_items}\n")

    # --- Search ---
    query = request.GET.get("q", "").strip()
    if query:
        song_items = [
            (num, name) for num, name in song_items
            if query.lower() in name.lower()
        ]

    # --- Pagination (100 per page) ---
    paginator = Paginator(song_items, 50)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    context = {
        "page_obj": page_obj,
        "query": query,
    }
    return render(request, "song_list02.html", context)

# user login/logour and register
def register_view(request):
    return request

def login_view(request):
    return request

def logout_view(request):
    return request