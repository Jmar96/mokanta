# websocket_app/consumers.py
import json
from channels.generic.websocket import AsyncWebsocketConsumer

class LyricsConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.channel_layer.group_add("karaoke", self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard("karaoke", self.channel_name)

    async def lyrics_message(self, event):
        await self.send(text_data=json.dumps({
            "lyrics": event["text"]
        }))
