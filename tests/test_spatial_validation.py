"""Run with python -m unittest discover -s tests -p test_spatial_validation.py."""
import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
import spatial_validation


class SpatialValidationTests(unittest.TestCase):
    def test_synthetic_invariants(self):
        spatial_validation.self_test()


if __name__=='__main__':
    unittest.main()
