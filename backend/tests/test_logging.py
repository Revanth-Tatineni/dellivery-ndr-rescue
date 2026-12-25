import json
import logging
import sys

from app.core.logging_config import MaskedJsonFormatter


def render(message, exc_info=None, **extra):
    record = logging.makeLogRecord(
        {"name": "t", "levelname": "INFO", "msg": message, "exc_info": exc_info, **extra}
    )
    return json.loads(MaskedJsonFormatter().format(record))


def test_masks_message_and_extra_fields():
    entry = render("phone 9167021521", awb="DLV1", phone="9167021521")
    assert entry["message"] == "phone [PHONE]"
    assert entry["phone"] == "[REDACTED]"
    assert entry["awb"] == "DLV1"


def test_exception_message_is_not_logged():
    try:
        raise ValueError("bad address: 108, Civil Lines")
    except ValueError:
        entry = render("failed", exc_info=sys.exc_info())
    assert entry["error_type"] == "ValueError"
    assert entry["stack"]
    assert "Civil Lines" not in json.dumps(entry)
