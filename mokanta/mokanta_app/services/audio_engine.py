# mokanta_app/services/audio_engine.py
import subprocess
import os
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent.parent.parent

def play_midi(file_path, soundfont=None):
    """
    Convert MIDI to audio using FluidSynth.
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output = f"output_{timestamp}.wav"

    if soundfont is None:
        soundfont = BASE_DIR / "mokanta_app" / "services" / "GeneralUser-GS.sf2"

    fluidsynth_exe = r"D:\Program Files\fluidsynth\fluidsynth-v2.6.1-win10-x64-cpp11\bin\fluidsynth.exe"  # full path dito bro

    if not os.path.exists(soundfont):
        raise FileNotFoundError(f"SoundFont file not found at {soundfont}")

    # save output.wav inside media/
    output_path = BASE_DIR / "media" / output

    # print(f"output_path: {output_path}\noutput_path.name: {output_path.name}")

    cmd = [
        fluidsynth_exe,
        "-F", str(output_path),      # WAV output file first
        "-ni", str(soundfont),  # SoundFont
        str(file_path)          # MIDI/KAR file
    ]

    subprocess.run(cmd, check=True)
    return output   # return filename only
