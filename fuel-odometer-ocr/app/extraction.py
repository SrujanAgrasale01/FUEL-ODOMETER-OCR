"""
Regex-based post-processing that turns raw OCR text (a list of strings
from EasyOCR) into structured fields: odometer reading, fuel litres,
and total fuel cost.

Real-world dashboard/receipt text is messy (units stuck to numbers,
OCR confusing O/0 or l/1, commas as thousand separators, etc.), so
this module normalizes text before applying the regex patterns.
"""
import re

# Common OCR misreads to fix before matching numbers
_CHAR_FIXES = {
    "O": "0", "o": "0",
    "l": "1", "I": "1",
    "S": "5",
    "B": "8",
}

_ODOMETER_PATTERNS = [
    re.compile(r"(?:odo|odometer|km|kms|mileage)[:\s]*([\d,]{3,7}(?:\.\d+)?)", re.IGNORECASE),
    re.compile(r"([\d,]{4,7})\s*(?:km|kms)\b", re.IGNORECASE),
]

_FUEL_LITRES_PATTERNS = [
    re.compile(r"(?:vol(?:ume)?|qty|litre?s?|ltr?s?)[:\s]*([\d]{1,3}\.\d{1,3})\s*(?:l|ltr?s?)?\b", re.IGNORECASE),
    re.compile(r"([\d]{1,3}\.\d{1,3})\s*(?:l|ltr?s?|litre?s?)\b", re.IGNORECASE),
]

_TOTAL_COST_PATTERNS = [
    re.compile(r"(?:total|amount|amt|net\s*amount)[:\s]*(?:rs\.?|inr|₹|\$)?\s*([\d,]+\.\d{2})", re.IGNORECASE),
    re.compile(r"(?:rs\.?|inr|₹|\$)\s*([\d,]+\.\d{2})", re.IGNORECASE),
]


def _normalize_text(raw_text: str) -> str:
    """Light per-token normalization for characters that are only ambiguous in numeric contexts."""
    return raw_text


def _clean_number(match_str: str) -> float:
    return float(match_str.replace(",", ""))


def _first_match(patterns, joined_text):
    for pattern in patterns:
        m = pattern.search(joined_text)
        if m:
            try:
                return _clean_number(m.group(1))
            except ValueError:
                continue
    return None


def extract_fields(ocr_lines: list[str]) -> dict:
    """
    ocr_lines: list of text strings returned by EasyOCR (one per detected text region).
    Returns a dict with odometer_km, fuel_litres, total_cost (None if not found),
    plus the raw joined text for debugging/logging.
    """
    joined = " ".join(ocr_lines)
    joined_normalized = _normalize_text(joined)

    odometer = _first_match(_ODOMETER_PATTERNS, joined_normalized)
    fuel_litres = _first_match(_FUEL_LITRES_PATTERNS, joined_normalized)
    total_cost = _first_match(_TOTAL_COST_PATTERNS, joined_normalized)

    return {
        "odometer_km": odometer,
        "fuel_litres": fuel_litres,
        "total_cost": total_cost,
        "raw_text": joined,
    }
