import atexit
import json
import logging
import sys
import traceback
from datetime import UTC, datetime
from logging.handlers import QueueHandler, QueueListener
from queue import SimpleQueue

from app.core.masking import mask_text, mask_value
from app.core.request_context import request_id_var

_STANDARD_FIELDS = frozenset(vars(logging.makeLogRecord({}))) | {
    "message",
    "asctime",
    "taskName",
    "color_message",  # added by uvicorn, duplicates the message
}

_listener: QueueListener | None = None


class MaskedJsonFormatter(logging.Formatter):
    """Renders a record as one line of masked JSON."""

    def format(self, record: logging.LogRecord) -> str:
        entry = {
            "timestamp": datetime.fromtimestamp(record.created, UTC).isoformat(
                timespec="milliseconds"
            ),
            "level": record.levelname,
            "logger": record.name,
            "request_id": request_id_var.get(),
            "message": mask_text(record.getMessage()),
        }
        extra = {k: v for k, v in vars(record).items() if k not in _STANDARD_FIELDS}
        entry.update(mask_value(extra))

        if record.exc_info and record.exc_info[0]:
            # The exception message is dropped because it can quote customer input.
            entry["error_type"] = record.exc_info[0].__name__
            entry["stack"] = [
                f"{frame.filename}:{frame.lineno} {frame.name}"
                for frame in traceback.extract_tb(record.exc_info[2])
            ]
        return json.dumps(entry, ensure_ascii=False)


def setup_logging(level: str) -> None:
    """Format on the calling thread, write on a background thread."""
    global _listener
    if _listener is not None:
        return

    # Windows consoles default to cp1252, which cannot print Hindi or Tamil.
    sys.stdout.reconfigure(encoding="utf-8")

    queue: SimpleQueue = SimpleQueue()
    queue_handler = QueueHandler(queue)
    queue_handler.setFormatter(MaskedJsonFormatter())

    root = logging.getLogger()
    root.setLevel(level)
    root.handlers = [queue_handler]

    for name in ("uvicorn", "uvicorn.error"):
        uvicorn_logger = logging.getLogger(name)
        uvicorn_logger.handlers = []
        uvicorn_logger.propagate = True
    # RequestContextMiddleware logs requests instead; this one includes query strings.
    logging.getLogger("uvicorn.access").disabled = True

    _listener = QueueListener(queue, logging.StreamHandler(sys.stdout))
    _listener.start()
    atexit.register(_listener.stop)
