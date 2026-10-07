import logging
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from django.http import HttpResponse
from django.test import RequestFactory, SimpleTestCase

from mokanta.logging import DailyLogFileHandler, RequestLoggingMiddleware


class DailyLogFileHandlerTests(SimpleTestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.log_dir = Path(self.temp_dir.name)
        self.handler = DailyLogFileHandler(self.log_dir)
        self.handler.setFormatter(logging.Formatter("%(message)s"))
        self.addCleanup(self.handler.close)

    def emit(self, message):
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname=__file__,
            lineno=1,
            msg=message,
            args=(),
            exc_info=None,
        )
        self.handler.handle(record)

    def test_appends_to_existing_file_for_the_same_date(self):
        existing_log = self.log_dir / "mokanta_django_log_20261007_010203.log"
        existing_log.write_text("earlier record\n", encoding="utf-8")
        today = datetime(2026, 10, 7, 12, 0, tzinfo=timezone.utc)

        with patch("mokanta.logging.timezone.localtime", return_value=today):
            self.emit("later record")

        self.assertEqual(
            existing_log.read_text(encoding="utf-8"),
            "earlier record\nlater record\n",
        )
        self.assertEqual(len(list(self.log_dir.glob("*.log"))), 1)

    def test_creates_a_new_file_when_the_date_changes(self):
        first_day = datetime(2026, 10, 7, 23, 59, tzinfo=timezone.utc)
        next_day = datetime(2026, 10, 8, 0, 0, tzinfo=timezone.utc)

        with patch(
            "mokanta.logging.timezone.localtime",
            side_effect=[first_day, next_day],
        ):
            self.emit("first day")
            self.emit("next day")

        first_log = self.log_dir / "mokanta_django_log_20261007_235900.log"
        second_log = self.log_dir / "mokanta_django_log_20261008_000000.log"
        self.assertEqual(first_log.read_text(encoding="utf-8"), "first day\n")
        self.assertEqual(second_log.read_text(encoding="utf-8"), "next day\n")


class RequestLoggingMiddlewareTests(SimpleTestCase):
    def test_logs_successful_response_at_info_level(self):
        middleware = RequestLoggingMiddleware(lambda request: HttpResponse(status=200))
        request = RequestFactory().get("/health/")

        with patch.object(middleware.logger, "log") as log:
            middleware(request)

        self.assertEqual(log.call_args.args[0], logging.INFO)
        self.assertEqual(
            log.call_args.args[2:5],
            ("GET", "/health/", 200),
        )

    def test_logs_server_error_at_error_level(self):
        middleware = RequestLoggingMiddleware(lambda request: HttpResponse(status=500))
        request = RequestFactory().get("/health/")

        with patch.object(middleware.logger, "log") as log:
            middleware(request)

        self.assertEqual(log.call_args.args[0], logging.ERROR)
