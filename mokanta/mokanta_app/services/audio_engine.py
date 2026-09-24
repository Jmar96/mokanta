# mokanta_app/services/audio_engine.py
import subprocess
import os
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent.parent.parent

def play_midi(file_path, soundfont=None, volume_boost=True, vol_gain=2.0):
    """
    Convert MIDI to audio using FluidSynth.
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output = f"output_{timestamp}.wav"

    if soundfont is None:
        soundfont = BASE_DIR / "mokanta_app" / "services" / "GeneralUser-GS.sf2"
    if not os.path.exists(soundfont):
        raise FileNotFoundError(f"SoundFont file not found at {soundfont}")

    fluidsynth_exe = r"D:\Program Files\fluidsynth\fluidsynth-v2.6.1-win10-x64-cpp11\bin\fluidsynth.exe"  # full path dito bro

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

    # 🔊 Optional Boost volume gamit ffmpeg
    if volume_boost:
        boosted_path = BASE_DIR / "media" / f"boosted_{timestamp}.wav"
        ffmpeg_exe = r"D:\Program Files\ffmpeg\ffmpeg-2026-09-24-git-5253641e62-full_build\bin\ffmpeg.exe"  # adjust kung saan mo nilagay

        subprocess.run([
            ffmpeg_exe, "-y", "-i", str(output_path),
            "-filter:a", f"volume={vol_gain}",
            str(boosted_path)
        ], check=True)
        return boosted_path.name # return filename only

    return output   # return filename only
