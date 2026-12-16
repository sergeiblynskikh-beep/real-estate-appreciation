"""Run with python -m unittest discover -s tests -p test_local_models.py."""
import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
import local_models


class LocalModelTests(unittest.TestCase):
    def test_synthetic_invariants(self):
        local_models.self_test()


if __name__=='__main__':
    unittest.main()
