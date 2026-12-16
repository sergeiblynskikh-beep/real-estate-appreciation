"""Run with python -m unittest discover -s tests -p test_cross_index.py."""
import sys
from pathlib import Path
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import cross_index
import cross_index_diagnostics


class CrossIndexTests(unittest.TestCase):
    def test_synthetic_invariants(self):
        cross_index.self_test()

    def test_diagnostic_invariants(self):
        cross_index_diagnostics.self_test()


if __name__=='__main__':
    unittest.main()
