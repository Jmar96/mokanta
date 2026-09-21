# mokanta_app/services/midi_parser.py
from mido import MidiFile

def parse_midi(file_path):
    midi = MidiFile(file_path)
    lyrics = []
    events = []

    for track in midi.tracks:
        print(f"track: {track}")
        for msg in track:
            # print(f"msg: {msg}")
            # Lyrics (kar files)
            if msg.type in ['lyrics']: #, 'text', 'marker'
                lyrics.append({'time': msg.time, 'text': msg.text})
            # Notes
            if msg.type in ['note_on', 'note_off']:
                events.append({
                    'time': msg.time,
                    'type': msg.type,
                    'note': msg.note,
                    'velocity': msg.velocity
                })

    return {
        'tracks': len(midi.tracks),
        'ticks_per_beat': midi.ticks_per_beat,
        'lyrics': lyrics if lyrics else None,
        'events': events
    }
