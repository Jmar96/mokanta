from django.apps import AppConfig
from mokanta_app.database import create_song_list


class MokantaAppConfig(AppConfig):
    name = 'mokanta_app'

    def ready(self):
        create_song_list()