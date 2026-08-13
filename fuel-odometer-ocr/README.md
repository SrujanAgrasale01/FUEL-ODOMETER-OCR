# Fuel & Odometer OCR System

AI-based OCR pipeline that extracts **odometer readings**, **fuel litres**, and **total fuel cost** from Base64-encoded vehicle dashboard / fuel-receipt images.

## Tech Stack
Python, OpenCV, EasyOCR, Regex, Flask

## How it works
1. **Preprocessing** (`app/preprocessing.py`) — decode Base64 → grayscale → resize → denoise → adaptive threshold. Produces both a denoised-grayscale and a binary variant.
2. **OCR** (`app/ocr_engine.py`) — runs EasyOCR on both preprocessing variants, keeps whichever has higher average confidence.
3. **Extraction** (`app/extraction.py`) — regex-based post-processing pulls odometer / litres / cost out of noisy OCR text, correcting for common OCR misreads (O↔0, l↔1, etc.) and multiple label phrasings.
4. **API** (`app/main.py`) — Flask endpoint accepting a Base64 image and returning structured JSON.

## Setup
```bash
pip install -r requirements.txt
```

## Run the API
```bash
python -m app.main
# Server starts on http://0.0.0.0:5000
```

## API

### POST /extract
```json
{ "image_base64": "<base64 string, data-URI prefix optional>" }
```
Response:
```json
{
  "odometer_km": 45213.0,
  "fuel_litres": null,
  "total_cost": null,
  "ocr_confidence": 0.928,
  "ocr_variant_used": "gray",
  "raw_text": "045213 km"
}
```
Add `?debug=true` to also return `ocr_lines` (raw per-line OCR output) for troubleshooting.

### GET /health
Simple liveness check.

## Testing without real photos
`tests/generate_samples.py` creates synthetic placeholder odometer/receipt images (for a quick smoke test). **Swap these for real dashboard/fuel-station photos** before relying on this for production accuracy — synthetic images are clean and don't reflect real-world glare, blur, or angle issues.

```bash
python tests/test_pipeline.py
```

## Known limitations / next steps
- Regex patterns are tuned for common formats (`Odo: 45213 km`, `Volume: 12.5 L`, `Total: Rs. 1050.75`) — real receipts may need pattern additions.
- No GPU acceleration configured (`gpu=False` in `ocr_engine.py`) — flip to `True` if deploying with CUDA for faster inference.
- Currently English-only OCR (`easyocr.Reader(["en"])`).
