import pytest

from app.core.masking import REDACTED, mask_text, mask_value


@pytest.mark.parametrize(
    "phone",
    [
        "9167021521",
        "+91 9167021521",
        "+91-91670-21521",
        "919167021521",
        "09167021521",
        "९१६७०२१५२१",
    ],
)
def test_masks_phone_formats(phone):
    assert mask_text(f"call {phone} now") == "call [PHONE] now"


@pytest.mark.parametrize("pincode", ["560038", "560 038", "११००१६"])
def test_masks_pincodes(pincode):
    assert mask_text(f"pincode {pincode}.") == "pincode [PINCODE]."


def test_masks_email():
    assert mask_text("mail a.b+c@example.co.in") == "mail [EMAIL]"


@pytest.mark.parametrize("text", ["DLVSAMPLE100000", "NDRE8A300001", "cod 399", "2026-12-28"])
def test_keeps_ids_amounts_and_dates(text):
    assert mask_text(text) == text


def test_redacts_sensitive_keys_at_any_depth():
    event = {"awb": "DLV1", "customer": {"name": "Kavya"}, "items": [{"Line1": "108, Civil Lines"}]}
    assert mask_value(event) == {
        "awb": "DLV1",
        "customer": REDACTED,
        "items": [{"Line1": REDACTED}],
    }
