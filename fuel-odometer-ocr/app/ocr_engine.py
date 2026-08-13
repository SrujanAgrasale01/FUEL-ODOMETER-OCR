"""
Thin wrapper around EasyOCR. Loaded once (model init is slow) and reused
across requests. Runs OCR on both the denoised-grayscale and binary
preprocessing variants, and keeps whichever gives higher average confidence.
"""
import easyocr

from app.preprocessing import preprocess_pipeline
from app.extraction import extract_fields

_reader = None


def get_reader():
    global _reader
    if _reader is None:
        # gpu=False: container has no CUDA device attached; set True if deploying on GPU hardware
        _reader = easyocr.Reader(["en"], gpu=False)
    return _reader


def _run_ocr(image, min_confidence: float = 0.35):
    reader = get_reader()
    results = reader.readtext(image)
    lines = [text for (_bbox, text, conf) in results if conf >= min_confidence]
    avg_conf = (sum(conf for (_b, _t, conf) in results) / len(results)) if results else 0.0
    return lines, avg_conf


def process_image(b64_string: str) -> dict:
    """
    Full pipeline: preprocess -> OCR (try two variants) -> regex extraction.
    Returns the extracted fields plus metadata about which variant was used.
    """
    variants = preprocess_pipeline(b64_string)

    lines_gray, conf_gray = _run_ocr(variants["gray"])
    lines_binary, conf_binary = _run_ocr(variants["binary"])

    if conf_binary >= conf_gray:
        chosen_lines, chosen_variant, chosen_conf = lines_binary, "binary", conf_binary
    else:
        chosen_lines, chosen_variant, chosen_conf = lines_gray, "gray", conf_gray

    fields = extract_fields(chosen_lines)
    fields["ocr_variant_used"] = chosen_variant
    fields["ocr_confidence"] = round(chosen_conf, 3)
    fields["ocr_lines"] = chosen_lines
    return fields
