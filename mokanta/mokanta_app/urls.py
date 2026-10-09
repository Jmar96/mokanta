# mokanta_app/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path(route="home", view=views.home, name="home"),
    path(route="mokanta", view=views.mokanta_page, name="mokanta_page"),
    path("player-lock/acquire/", views.acquire_player_lock, name="acquire_player_lock"),
    path("player-lock/heartbeat/", views.heartbeat_player_lock, name="heartbeat_player_lock"),
    path("player-lock/release/", views.release_player_lock, name="release_player_lock"),
    path("player-unavailable/", views.player_unavailable_view, name="player_unavailable"),
    path('karaoke/', views.karaoke_player_view, name='karaoke_player'),
    path('songs/', views.karaoke_songs_view, name='karaoke_songs'),
    path('demo/player/', views.player_view, name='demo_player'),
    path('demo/songlist/', views.song_list, name='demo_song_list'),
    path('demo/logout/', views.demo_logout_view, name='demo_logout'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
]