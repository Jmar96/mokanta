# mokanta_app/services/audio_engine.py
import subprocess
import os

def play_midi(file_path, soundfont="GeneralUser-GS.sf2", output="output.wav"):
    """
    Convert MIDI to audio using FluidSynth.
    soundfont: path to .sf2 file (SoundFont)
    output: generated audio file
    """
    if not os.path.exists(soundfont):
        raise FileNotFoundError("SoundFont file not found!")

    cmd = [
        "fluidsynth",
        "-ni", soundfont,
        file_path,
        "-F", output,
        "-r", "44100"
    ]
    subprocess.run(cmd, check=True)
    return output
