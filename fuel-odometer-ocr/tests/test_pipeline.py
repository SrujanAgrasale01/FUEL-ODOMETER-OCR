import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from tests.generate_samples import make_odometer_image, make_fuel_receipt_image, to_base64
from app.ocr_engine import process_image


def run():
    odo_path = make_odometer_image()
    receipt_path = make_fuel_receipt_image()

    print("=== Odometer image ===")
    result_odo = process_image(to_base64(odo_path))
    for k, v in result_odo.items():
        print(f"  {k}: {v}")

    print("\n=== Fuel receipt image ===")
    result_receipt = process_image(to_base64(receipt_path))
    for k, v in result_receipt.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    run()
