# api/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('play/<str:filename>/', views.play_song, name='play_song'),
    path('reserve_song/<str:songNumber>/<str:fileName>/<str:userName>/', views.reserve_song, name='reserve_song'),
    path('demo_reserve_song/<str:songNumber>/<str:fileName>/', views.reserve_demo_song, name='demo_reserve_song'),
    path('reserved/', views.reserved_songs, name='reserved_songs'),
    path('finish_song/', views.finish_song, name='finish_song'),

]
