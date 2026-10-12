# mokanta_app/services/midi_parser.py
import re
from mido import MidiFile

# Matches an embedded URL (http/https or bare "www.something") — converter
# watermarks almost always include one of these.
_URL_RE = re.compile(r'https?://|www\.', re.IGNORECASE)

# Known phrases used by common .kar converter tools/sites to stamp credit
# lines into the lyric/text track. Add to this list as you run into more.
_WATERMARK_KEYWORDS = (
    'converted with',
    'psruti',
    'sunfly',
    'karafun',
    'midikaraoke',
    'all rights reserved',
    'copyright',
    'edited by',
    '@yahoo',
    '@gmail',
    'quantum',
    'vertrie',
    'program',
    'programmed by',
    'www.',
    'http://',
    'sequence',
    'sequenced by',
    'midi',
    'midi karaoke',
    'midi file',
    'midi karaoke file',
    'midi karaoke song',
    'midi karaoke track',
    'midi karaoke version',
    'midi karaoke music',
    'remix',
    'remixed by',
    'toto',
    '{',
    'V.Saturno',
    'raymond lorica',
    'xfhd',
    'by fred',
)


def _is_junk_text(text: str) -> bool:
    """True if this text meta-event is a header/watermark/credit line,
    not an actual sung lyric."""
    # Common .kar convention: a text event starting with '@' is a header
    # (title, copyright, IPI, etc), not a lyric.
    if text.startswith('@'):
        return True
    if _URL_RE.search(text):
        return True
    lowered = text.lower()
    return any(keyword in lowered for keyword in _WATERMARK_KEYWORDS)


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
            if _is_junk_text(text):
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