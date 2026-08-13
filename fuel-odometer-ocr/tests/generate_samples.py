"""
Generates synthetic placeholder images so the OCR pipeline can be tested
end-to-end without real dashboard/receipt photos. Not meant to fully
mimic real-world noise -- swap these for real photos once available.
"""
import base64
import io
import os

from PIL import Image, ImageDraw, ImageFont

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "sample_images")
os.makedirs(OUT_DIR, exist_ok=True)


def _font(size):
    try:
        return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size)
    except OSError:
        return ImageFont.load_default()


def make_odometer_image(reading="045213", path="odometer.png"):
    img = Image.new("RGB", (400, 150), color=(10, 10, 10))
    draw = ImageDraw.Draw(img)
    draw.text((30, 50), f"{reading} km", fill=(0, 255, 100), font=_font(48))
    img.save(os.path.join(OUT_DIR, path))
    return os.path.join(OUT_DIR, path)


def make_fuel_receipt_image(litres="12.500", total="1050.75", path="receipt.png"):
    img = Image.new("RGB", (500, 300), color=(255, 255, 255))
    draw = ImageDraw.Draw(img)
    draw.text((20, 20), "FUEL RECEIPT", fill=(0, 0, 0), font=_font(28))
    draw.text((20, 80), f"Volume: {litres} L", fill=(0, 0, 0), font=_font(24))
    draw.text((20, 130), f"Rate: Rs. 98.40/L", fill=(0, 0, 0), font=_font(24))
    draw.text((20, 180), f"Total: Rs. {total}", fill=(0, 0, 0), font=_font(24))
    img.save(os.path.join(OUT_DIR, path))
    return os.path.join(OUT_DIR, path)


def to_base64(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


if __name__ == "__main__":
    odo_path = make_odometer_image()
    receipt_path = make_fuel_receipt_image()
    print("Generated:", odo_path, receipt_path)
