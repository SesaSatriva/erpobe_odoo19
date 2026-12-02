import importlib.util
import unittest
from decimal import Decimal
from pathlib import Path


BASE = (
    Path(__file__).resolve().parents[1]
    / "scripts"
    / "manual_calculation_verification"
)


def load_module(name):
    spec = importlib.util.spec_from_file_location(name, BASE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


calculations = load_module("calculations")


class ManualCalculationVerificationTest(unittest.TestCase):
    def test_weighted_average_uses_decimal(self):
        value, numerator, denominator, _ = calculations.weighted_average([
            {"value": "67.75", "weight": "50"},
            {"value": "88.80", "weight": "50"},
        ])
        self.assertEqual(value, Decimal("78.275"))
        self.assertEqual(numerator, Decimal("7827.5"))
        self.assertEqual(denominator, Decimal("100"))

    def test_status_boundaries(self):
        status, difference = calculations.classify_difference(
            Decimal("54.041667"), Decimal("54.04")
        )
        self.assertEqual(status, "MATCH")
        self.assertEqual(difference, Decimal("0.001667"))

        status, _ = calculations.classify_difference(
            Decimal("100"), Decimal("99.98")
        )
        self.assertEqual(status, "MINOR DIFFERENCE")

        status, _ = calculations.classify_difference(
            Decimal("100"), Decimal("99.97")
        )
        self.assertEqual(status, "MISMATCH")

    def test_zero_weight_is_not_comparable(self):
        value, _, denominator, _ = calculations.weighted_average([
            {"value": "80", "weight": "0"},
        ])
        self.assertIsNone(value)
        self.assertEqual(denominator, Decimal("0"))


if __name__ == "__main__":
    unittest.main()
