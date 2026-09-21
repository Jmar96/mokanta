# mokanta_app/services/lyrics_sync.py
import asyncio
import json
from channels.layers import get_channel_layer

async def send_lyrics(lyrics, group_name="karaoke"):
    """
    Send lyrics events to WebSocket group in sync.
    """
    channel_layer = get_channel_layer()
    for line in lyrics:
        await asyncio.sleep(line['time'] / 1000.0)  # convert ticks to seconds approx
        await channel_layer.group_send(
            group_name,
            {
                "type": "lyrics.message",
                "text": line['text']
            }
        )
