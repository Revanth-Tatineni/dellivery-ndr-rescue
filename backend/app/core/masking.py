"""PII masking for logs.

Patterns catch phones, emails and pincodes. Free-text addresses have no reliable
pattern, so they are only protected by key: never put customer text in a log message.
"""

import re
from typing import Any

REDACTED = "[REDACTED]"

SENSITIVE_KEYS = frozenset(
    {
        "address",
        "api_key",
        "authorization",
        "customer",
        "customer_name",
        "email",
        "landmark",
        "line1",
        "name",
        "password",
        "phone",
        "pincode",
        "text",
        "tms_api_key",
    }
)

# IDs such as DLVSAMPLE100000 end in digits, so a match may not touch a Latin letter.
_START = r"(?<![A-Za-z_\d])"
_END = r"(?![A-Za-z_\d])"

_PATTERNS = (
    (re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"), "[EMAIL]"),
    # \d also matches Devanagari and Tamil digits.
    (re.compile(rf"{_START}(?:\+?91[\s-]?|0)?[6-9६-९௬-௯](?:[\s-]?\d){{9}}{_END}"), "[PHONE]"),
    (re.compile(rf"{_START}[1-9१-९௧-௯]\d{{2}}\s?\d{{3}}{_END}"), "[PINCODE]"),
)


def mask_text(text: str) -> str:
    for pattern, replacement in _PATTERNS:
        text = pattern.sub(replacement, text)
    return text


def mask_value(value: Any) -> Any:
    """Mask nested data, redacting sensitive keys completely."""
    if isinstance(value, str):
        return mask_text(value)
    if isinstance(value, dict):
        return {
            key: REDACTED if str(key).lower() in SENSITIVE_KEYS else mask_value(item)
            for key, item in value.items()
        }
    if isinstance(value, (list, tuple, set)):
        return [mask_value(item) for item in value]
    if value is None or isinstance(value, (bool, int, float)):
        return value
    return mask_text(str(value))
