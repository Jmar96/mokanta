# mokanta_app/services/audio_engine.py
import subprocess
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent

def play_midi(file_path, soundfont=None, output="output.wav"):
    """
    Convert MIDI to audio using FluidSynth.
    """
    if soundfont is None:
        soundfont = BASE_DIR / "mokanta_app" / "services" / "GeneralUser-GS.sf2"

    if not os.path.exists(soundfont):
        raise FileNotFoundError(f"SoundFont file not found at {soundfont}")

    cmd = [
        "fluidsynth",
        "-ni", str(soundfont),
        str(file_path),
        "-F", output,
        "-r", "44100"
    ]
    subprocess.run(cmd, check=True)
    return output
