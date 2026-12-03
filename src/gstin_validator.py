import re

GSTIN_PATTERN = re.compile(r"^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][1-9A-Z]Z[0-9A-Z]$")

def validate_gstin_format(value):
    """Checks GSTIN-shaped syntax only; does not verify registration or checksum."""
    if value is None:
        return False
    return bool(GSTIN_PATTERN.fullmatch(str(value).strip().upper()))
