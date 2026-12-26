import sys, unittest
sys.path.insert(0, "tools")
from intensity import intensity_kg_per_1k_revenue, intensity_by_period, intensity_change, meets_target

P = [("2025", 5000.0, 100000.0), ("2026", 4000.0, 100000.0)]

class T(unittest.TestCase):
    def test_intensity(self):
        self.assertEqual(intensity_kg_per_1k_revenue(5000.0, 100000.0), 50.0)
        self.assertEqual(intensity_by_period(P), {"2025": 50.0, "2026": 40.0})
    def test_change(self):
        self.assertEqual(intensity_change(P), -20.0)
        self.assertTrue(meets_target(P, 45.0))
        self.assertFalse(meets_target(P, 35.0))
    def test_errors(self):
        with self.assertRaises(ValueError):
            intensity_kg_per_1k_revenue(10.0, 0)
        with self.assertRaises(ValueError):
            intensity_change([("2025", 1.0, 1000.0)])

if __name__ == "__main__":
    unittest.main()
