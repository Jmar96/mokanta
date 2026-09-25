"""
Django management command: cleanup_old_wavs

Deletes .wav files under MEDIA_ROOT (recursively) that are older than a
configurable age (default: 60 minutes / 1 hour), based on last-modified time.

USAGE
-----
Run once (checks now, deletes old wav files, exits):

    python manage.py cleanup_old_wavs

Run continuously (checks every hour, forever — good for a long-running
process/terminal window, no external scheduler needed):

    python manage.py cleanup_old_wavs --loop

Change the age threshold (e.g. delete anything older than 30 minutes):

    python manage.py cleanup_old_wavs --max-age-minutes 30

WHERE TO PUT THIS FILE
-----------------------
Django management commands must live inside an app, under:

    <your_app>/management/commands/cleanup_old_wavs.py

Both "management" and "management/commands" need an empty __init__.py file
inside them so Django treats them as Python packages. Example structure
(assuming your app is called "player"):

    mokanta/
        player/
            management/
                __init__.py
                commands/
                    __init__.py
                    cleanup_old_wavs.py   <-- this file

SCHEDULING IT HOURLY ON WINDOWS (if you don't use --loop)
-----------------------------------------------------------
1. Open Task Scheduler -> Create Task.
2. Trigger: Repeat every 1 hour, indefinitely.
3. Action: Start a program.
   Program/script:   D:\Projects\Python\mokanta_prototype\venv\Scripts\python.exe
   (or wherever your Python/venv executable is)
   Arguments:         manage.py cleanup_old_wavs
   Start in:          D:\Projects\Python\mokanta_prototype\mokanta

This will run the cleanup every hour even if your Django server or terminal
isn't open.
"""

import time
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils import timezone


class Command(BaseCommand):
    help = "Deletes .wav files under MEDIA_ROOT that are older than 1 hour (configurable)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--loop",
            action="store_true",
            help="Run forever, checking every hour instead of running once and exiting.",
        )
        parser.add_argument(
            "--max-age-minutes",
            type=int,
            default=60,
            help="Delete .wav files older than this many minutes (default: 60).",
        )
        parser.add_argument(
            "--check-interval-minutes",
            type=int,
            default=60,
            help="When using --loop, how often to check (default: 60 minutes).",
        )

    def handle(self, *args, **options):
        loop = options["loop"]
        max_age_seconds = options["max_age_minutes"] * 60
        check_interval_seconds = options["check_interval_minutes"] * 60

        if loop:
            self.stdout.write(self.style.WARNING(
                f"Cleanup loop started. Checking every {options['check_interval_minutes']} "
                f"minute(s) for .wav files older than {options['max_age_minutes']} minute(s). "
                f"Press Ctrl+C to stop."
            ))
            try:
                while True:
                    self.cleanup(max_age_seconds)
                    time.sleep(check_interval_seconds)
            except KeyboardInterrupt:
                self.stdout.write(self.style.WARNING("Cleanup loop stopped."))
        else:
            self.cleanup(max_age_seconds)

    def cleanup(self, max_age_seconds):
        media_root = Path(settings.MEDIA_ROOT)

        if not media_root.exists():
            self.stdout.write(self.style.ERROR(f"MEDIA_ROOT does not exist: {media_root}"))
            return

        now = time.time()
        deleted = 0
        checked = 0

        # rglob searches all subfolders too (e.g. media/wav_files, media/midi_files/...)
        # but the *.wav pattern makes sure only wav files are matched/deleted.
        for wav_file in media_root.rglob("*.wav"):
            checked += 1
            try:
                age_seconds = now - wav_file.stat().st_mtime
                if age_seconds > max_age_seconds:
                    wav_file.unlink()
                    deleted += 1
                    self.stdout.write(
                        f"Deleted: {wav_file.relative_to(media_root)} "
                        f"(age: {age_seconds / 60:.1f} min)"
                    )
            except FileNotFoundError:
                # File got deleted by something else in between listing and unlinking.
                continue
            except PermissionError:
                self.stdout.write(self.style.ERROR(
                    f"Could not delete (file in use?): {wav_file.name}"
                ))

        self.stdout.write(self.style.SUCCESS(
            f"[{timezone.now().strftime('%Y-%m-%d %H:%M:%S')}] "
            f"Checked {checked} wav file(s), deleted {deleted}."
        ))