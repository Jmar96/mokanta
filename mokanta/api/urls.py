# api/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('play/<str:filename>/', views.play_song, name='play_song'),
]
