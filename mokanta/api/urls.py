# api/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('play/<str:filename>/', views.play_song, name='play_song'),
    path('reserve_song/<str:songNumber>/<str:fileName>/<str:userName>/', views.reserve_song, name='reserve_song'),
    
]
