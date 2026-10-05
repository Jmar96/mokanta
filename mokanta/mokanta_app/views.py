# mokanta_app/views.py
import os
from pathlib import Path
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.conf import settings
from django.core.paginator import Paginator
from django.shortcuts import render, redirect, HttpResponse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from mokanta_app.database import get_song_list
from .forms import RegisterForm


# Create your views here.
def home(request):
    return HttpResponse("hello")


def _get_background_videos():
    video_directory = Path(settings.BASE_DIR) / "mokanta_app" / "static" / "videos"
    return sorted(
        (path.name for path in video_directory.glob("*.mp4")),
        key=str.casefold,
    )


@login_required
def mokanta_page(request):
    return render(
        request=request,
        template_name="player.html",
        context={"background_videos": _get_background_videos()},
    )


# @login_required
def player_view(request):
    return render(
        request,
        "player.html",
        {"background_videos": _get_background_videos()},
    )


@login_required
def karaoke_player_view(request):
    return render(
        request,
        "karaoke_player.html",
        {"background_videos": _get_background_videos()},
    )


def _song_list_context(request):
    song_items = get_song_list()

    # --- Search ---
    query = request.GET.get("q", "").strip()
    if query:
        song_items = [
            (num, name) for num, name in song_items
            if query.lower() in name.lower()
        ]

    # --- Pagination (50 per page) ---
    paginator = Paginator(song_items, 50)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return {
        "page_obj": page_obj,
        "query": query,
    }


@login_required
def karaoke_songs_view(request):
    context = _song_list_context(request)
    return render(request, "karaoke_songs.html", context)


# @login_required
def song_list(request):
    nickname = request.session.get("demo_nickname", "")
    nickname_error = ""

    if request.method == "POST":
        nickname = request.POST.get("nickname", "").strip()
        if not nickname:
            nickname_error = "Please enter a nickname."
        elif len(nickname) > 32:
            nickname_error = "Nicknames must be 32 characters or fewer."
        else:
            request.session["demo_nickname"] = nickname
            request.session.set_expiry(60 * 60 * 24 * 365)
            return redirect("demo_song_list")

    context = {"nickname": nickname, "nickname_error": nickname_error}
    if nickname:
        context.update(_song_list_context(request))
    return render(request, "song_list02.html", context)


@require_POST
def demo_logout_view(request):
    request.session.pop("demo_nickname", None)
    return redirect("demo_song_list")


# ---------------------------------------------------------------
# user login / logout / register
# ---------------------------------------------------------------
def register_view(request):
    if request.user.is_authenticated:
        return redirect("song_list")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()   # date_registered is filled automatically
            messages.success(request, "Account created! You can now log in.")
            return redirect("login")
    else:
        form = RegisterForm()

    return render(request, "register.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("song_list")

    # login_required sends people here as /login/?next=/mokanta_app/player/
    next_url = request.POST.get("next") or request.GET.get("next", "")

    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())   # this also updates last_login_date
            if next_url and url_has_allowed_host_and_scheme(
                next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                return redirect(next_url)
            return redirect("song_list")
    else:
        form = AuthenticationForm(request)

    return render(request, "login.html", {"form": form, "next": next_url})


@require_POST   # Django 5+ logout must be a POST (button/form), not a plain link
def logout_view(request):
    logout(request)
    return redirect("login")