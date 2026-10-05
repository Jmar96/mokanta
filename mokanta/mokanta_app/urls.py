# mokanta_app/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path(route="home", view=views.home, name="home"),
    path(route="mokanta", view=views.mokanta_page, name="mokanta_page"),
    path('karaoke/', views.karaoke_player_view, name='karaoke_player'),
    path('songs/', views.karaoke_songs_view, name='karaoke_songs'),
    path('demo_player/', views.player_view, name='demo_player'),
    path('demo_songlist/', views.song_list, name='demo_song_list'),
    path('demo_logout/', views.demo_logout_view, name='demo_logout'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
]