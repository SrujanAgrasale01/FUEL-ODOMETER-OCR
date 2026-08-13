"""
Image preprocessing utilities for improving OCR accuracy on
odometer / fuel-receipt images before they are passed to EasyOCR.

Pipeline: decode -> grayscale -> resize -> denoise -> threshold
"""
import base64
import io

import cv2
import numpy as np
from PIL import Image


def decode_base64_image(b64_string: str) -> np.ndarray:
    """Decode a Base64 string (with or without a data-URI prefix) into a BGR numpy array."""
    if "," in b64_string and b64_string.strip().lower().startswith("data:"):
        b64_string = b64_string.split(",", 1)[1]

    img_bytes = base64.b64decode(b64_string)
    pil_img = Image.open(io.BytesIO(img_bytes)).convert("RGB")
    rgb_array = np.array(pil_img)
    bgr_array = cv2.cvtColor(rgb_array, cv2.COLOR_RGB2BGR)
    return bgr_array


def resize_image(image: np.ndarray, target_width: int = 800) -> np.ndarray:
    """Resize while preserving aspect ratio. Upscales small images (helps OCR on tiny digits)."""
    h, w = image.shape[:2]
    if w == 0:
        return image
    scale = target_width / float(w)
    new_size = (target_width, int(h * scale))
    interpolation = cv2.INTER_CUBIC if scale > 1 else cv2.INTER_AREA
    return cv2.resize(image, new_size, interpolation=interpolation)


def to_grayscale(image: np.ndarray) -> np.ndarray:
    return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)


def denoise(gray_image: np.ndarray) -> np.ndarray:
    return cv2.bilateralFilter(gray_image, d=9, sigmaColor=75, sigmaSpace=75)


def adaptive_threshold(gray_image: np.ndarray) -> np.ndarray:
    """Adaptive thresholding handles uneven lighting on dashboard photos better than a global threshold."""
    return cv2.adaptiveThreshold(
        gray_image,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        blockSize=31,
        C=15,
    )


def preprocess_pipeline(b64_string: str, target_width: int = 800) -> dict:
    """
    Run the full preprocessing pipeline and return intermediate + final images.
    Returns both the thresholded (binary) version and a denoised grayscale version,
    since EasyOCR sometimes performs better on grayscale than hard-binarized text
    depending on image quality -- caller can try both and keep the higher-confidence result.
    """
    original = decode_base64_image(b64_string)
    resized = resize_image(original, target_width)
    gray = to_grayscale(resized)
    denoised = denoise(gray)
    binary = adaptive_threshold(denoised)

    return {
        "original": original,
        "resized": resized,
        "gray": denoised,
        "binary": binary,
    }
