"""
Flask API for the Fuel & Odometer OCR system.

POST /extract
    body: {"image_base64": "<base64 string, data-URI prefix optional>"}
    resp: {
        "odometer_km": float | null,
        "fuel_litres": float | null,
        "total_cost": float | null,
        "ocr_confidence": float,
        "ocr_variant_used": "gray" | "binary",
        "raw_text": str
    }

GET /health
    resp: {"status": "ok"}
"""
from flask import Flask, request, jsonify

from app.ocr_engine import process_image

app = Flask(__name__)


@app.get("/health")
def health():
    return jsonify({"status": "ok"})


@app.post("/extract")
def extract():
    payload = request.get_json(silent=True) or {}
    b64_image = payload.get("image_base64")

    if not b64_image:
        return jsonify({"error": "Missing 'image_base64' in request body"}), 400

    try:
        result = process_image(b64_image)
    except Exception as exc:  # noqa: BLE001 - surface a clean error to the client
        return jsonify({"error": f"Failed to process image: {exc}"}), 422

    # Drop internal debug fields from the default response; keep them opt-in
    debug = request.args.get("debug", "false").lower() == "true"
    if not debug:
        result.pop("ocr_lines", None)

    return jsonify(result)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
