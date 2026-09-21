# mokanta_app/services/midi_parser.py
from mido import MidiFile

def parse_midi(file_path):
    midi = MidiFile(file_path)
    lyrics = []
    events = []

    elapsed_ms = 0.0

    # IMPORTANT: iterate over the MidiFile object itself (`for msg in midi`),
    # NOT `midi.tracks`. Iterating `midi.tracks` gives you raw delta *ticks*
    # per track, with no tempo conversion and no merging across tracks -
    # that's why timings were wrong before. Iterating the MidiFile merges all
    # tracks in playback order and converts each msg.time to seconds using
    # the file's tempo map automatically.
    for msg in midi:
        elapsed_ms += msg.time * 1000.0

        # .kar (karaoke MIDI) files store lyrics as 'text' meta events, not
        # the dedicated 'lyrics' event type. Standard MIDI lyric files can use
        # either, so we accept both.
        if msg.type in ('lyrics', 'text') and getattr(msg, 'text', None):
            text = msg.text
            # Common .kar convention: a text event starting with '@' at/near
            # time 0 is a header (title, copyright, IPI, etc), not a lyric.
            if text.startswith('@'):
                continue
            lyrics.append({'time': round(elapsed_ms), 'text': text})

        if msg.type in ('note_on', 'note_off'):
            events.append({
                'time': round(elapsed_ms),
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