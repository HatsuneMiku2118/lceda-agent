import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from lceda_agent import spec as spec_mod
from lceda_agent.backend import version_tuple
from lceda_agent.envelope import BackendError, check, parse_json


class EnvelopeTest(unittest.TestCase):
    def test_ok_returns_value(self):
        self.assertEqual(check({"ok": True, "value": {"a": 1}}), {"a": 1})

    def test_error_raises(self):
        with self.assertRaises(BackendError):
            check({"ok": False, "error": {"code": "X", "message": "m"}})

    def test_strict_value_required(self):
        with self.assertRaises(BackendError):
            check({"ok": True}, strict_value=True)

    def test_parse_with_noise(self):
        self.assertEqual(parse_json('log line\n{"ok": true}\n'), {"ok": True})


class VersionTest(unittest.TestCase):
    def test_tuple(self):
        self.assertEqual(version_tuple("4.1.70.abcdef01"), (4, 1, 70))

    def test_old_client_below_min(self):
        self.assertLess(version_tuple("3.2.186.b52e3e87"), version_tuple("4.1.70"))


class SpecTest(unittest.TestCase):
    def test_t1_case_is_valid(self):
        loaded = spec_mod.load(ROOT / "tests" / "cases" / "t1_555_blinker" / "spec.yaml")
        self.assertEqual(spec_mod.validate(loaded), [])

    def test_bad_layers_rejected(self):
        loaded = spec_mod.Spec(
            project_name="x",
            layers=3,
            outline={"width": 1, "height": 1},
            components=[{"ref": "U1", "part": "p", "footprint": "f", "qty": 1}],
        )
        self.assertTrue(spec_mod.validate(loaded))

    def test_duplicate_ref_rejected(self):
        loaded = spec_mod.Spec(
            project_name="x",
            layers=2,
            outline={"width": 1, "height": 1},
            components=[
                {"ref": "U1", "part": "p", "footprint": "f", "qty": 1},
                {"ref": "U1", "part": "p", "footprint": "f", "qty": 1},
            ],
        )
        self.assertTrue(any("重复 ref" in p for p in spec_mod.validate(loaded)))


if __name__ == "__main__":
    unittest.main()
