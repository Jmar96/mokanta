# mokanta_app/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path(route="home", view=views.home, name="home"),
    path(route="mokanta", view=views.mokanta_page, name="mokanta page"),
    path('player/', views.player_view, name='player'),
    path('songlist/', views.song_list, name='song list'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

]