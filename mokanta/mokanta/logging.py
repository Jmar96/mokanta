import logging
import time
from pathlib import Path

from django.utils import timezone


LOG_FILENAME_PREFIX = "mokanta_django_log_"


class DailyLogFileHandler(logging.Handler):
    def __init__(self, log_dir):
        super().__init__()
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.stream = None
        self.current_date = None

    def emit(self, record):
        try:
            now = timezone.localtime()
            if self.current_date != now.date() or self.stream is None:
                self._open_for_date(now)

            self.stream.write(self.format(record) + "\n")
            self.flush()
        except Exception:
            self.handleError(record)

    def _open_for_date(self, now):
        self._close_stream()
        date_stamp = now.strftime("%Y%m%d")
        existing_files = sorted(
            self.log_dir.glob(f"{LOG_FILENAME_PREFIX}{date_stamp}_*.log")
        )
        if existing_files:
            log_path = existing_files[-1]
        else:
            log_path = self.log_dir / (
                f"{LOG_FILENAME_PREFIX}{now.strftime('%Y%m%d_%H%M%S')}.log"
            )

        self.stream = log_path.open("a", encoding="utf-8")
        self.current_date = now.date()

    def _close_stream(self):
        if self.stream is not None:
            self.stream.close()
            self.stream = None

    def flush(self):
        if self.stream is not None:
            self.stream.flush()

    def close(self):
        self.acquire()
        try:
            self._close_stream()
            self.current_date = None
            super().close()
        finally:
            self.release()


class RequestLoggingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        self.logger = logging.getLogger("mokanta.requests")

    def __call__(self, request):
        start_time = time.perf_counter()
        response = self.get_response(request)
        duration_ms = (time.perf_counter() - start_time) * 1000
        status_code = response.status_code
        if status_code >= 500:
            level = logging.ERROR
        elif status_code >= 400:
            level = logging.WARNING
        else:
            level = logging.INFO

        self.logger.log(
            level,
            "%s %s returned %d in %.2f ms",
            request.method,
            request.path,
            status_code,
            duration_ms,
        )
        return response
