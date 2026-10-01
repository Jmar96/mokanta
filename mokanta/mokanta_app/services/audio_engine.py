# mokanta_app/services/audio_engine.py
import subprocess
import uuid
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
SERVICES_DIR = BASE_DIR / "mokanta_app" / "services"
MEDIA_DIR = BASE_DIR / "media"

# Jaymar Fluidsynth and FFMPEG EXE Directory
# FLUIDSYNTH_EXE = (
#     r"D:\Program Files\fluidsynth\fluidsynth-v2.6.1-win10-x64-cpp11\bin\fluidsynth.exe"
# )
# FFMPEG_EXE = r"D:\Program Files\ffmpeg\ffmpeg-2026-09-24-git-5253641e62-full_build\bin\ffmpeg.exe"

# Jabez Fluidsynth and FFMPEG EXE Directory
FLUIDSYNTH_EXE = r"D:\Program Files (x86)\fluidsynth\fluidsynth-v2.6.1-win10-x64-cpp11\bin\fluidsynth.exe"
FFMPEG_EXE = r"D:\Program Files (x86)\ffmpeg\ffmpeg-2026-09-28-git-84779ade26-full_build\bin\ffmpeg.exe"

# Same sample rate for every render so multiple WAVs line up exactly
SAMPLE_RATE = 44100


def _render(soundfonts, midi_path, out_path):
    """
    Render one MIDI/KAR file to WAV with FluidSynth.

    `soundfonts` is a list. FluidSynth loads them in order, and when two
    SoundFonts define the same bank/preset, the LAST one loaded wins.
    So [GeneralUser-GS, drum.sf2] -> drum.sf2 overrides the drum kit.
    """
    subprocess.run(
        [
            FLUIDSYNTH_EXE,
            "-ni",
            "-r",
            str(SAMPLE_RATE),
            "-F",
            str(out_path),
            *[str(sf) for sf in soundfonts],
            str(midi_path),
        ],
        check=True,
    )


def play_midi(
    file_path,
    soundfont=None,
    drum_sf=None,
    volume_boost=True,
    vol_gain=2.0,
    layered=False,
    drum_weight=1.0,
):
    """
    Convert MIDI/KAR to WAV. Returns the final filename only (file is in media/).

    layered=False (default): ONE FluidSynth render with both SoundFonts loaded
        (GeneralUser-GS first, drum.sf2 last so its drums override).
    layered=True: TWO renders (one per SoundFont), mixed together with ffmpeg.
        The sum is louder, so consider vol_gain around 1.5.

    Intermediate WAVs are always deleted; only the final WAV is kept.
    """
    soundfont = Path(soundfont) if soundfont else SERVICES_DIR / "GeneralUser-GS.sf2"
    drum_sf = Path(drum_sf) if drum_sf else SERVICES_DIR / "drum.sf2"

    for sf in (soundfont, drum_sf):
        if not sf.exists():
            raise FileNotFoundError(f"SoundFont file not found at {sf}")

    MEDIA_DIR.mkdir(exist_ok=True)

    # timestamp + short random id so two requests in the same second don't collide
    job_id = f"{datetime.now():%Y%m%d_%H%M%S}_{uuid.uuid4().hex[:6]}"
    final_name = f"{'boosted' if volume_boost else 'output'}_{job_id}.wav"
    final_path = MEDIA_DIR / final_name

    temps = []
    success = False
    try:
        if layered:
            main_wav = MEDIA_DIR / f"main_{job_id}.wav"
            drum_wav = MEDIA_DIR / f"drum_{job_id}.wav"
            temps += [main_wav, drum_wav]

            _render([soundfont], file_path, main_wav)
            _render([drum_sf], file_path, drum_wav)

            inputs = [main_wav, drum_wav]
            graph = (
                "[0:a][1:a]amix=inputs=2:duration=longest:normalize=0:"
                f"weights='1 {drum_weight}'"
            )
        else:
            raw_wav = MEDIA_DIR / f"raw_{job_id}.wav"
            temps.append(raw_wav)

            # one render, both SoundFonts (order matters: drum.sf2 last)
            _render([soundfont, drum_sf], file_path, raw_wav)

            inputs = [raw_wav]
            graph = "[0:a]anull"

        if volume_boost:
            # alimiter prevents harsh clipping after the gain
            graph += f",volume={vol_gain},alimiter=limit=0.95"
        graph += "[out]"

        cmd = [FFMPEG_EXE, "-y"]
        for wav in inputs:
            cmd += ["-i", str(wav)]
        cmd += [
            "-filter_complex",
            graph,
            "-map",
            "[out]",
            "-c:a",
            "pcm_s16le",
            str(final_path),
        ]
        subprocess.run(cmd, check=True)

        success = True
        return final_name
    finally:
        # always delete the intermediates, even if something failed
        for tmp in temps:
            tmp.unlink(missing_ok=True)
        # don't leave a half-written final file behind on failure
        if not success:
            final_path.unlink(missing_ok=True)
