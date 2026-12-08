"""Verify live-audit-start-marker through the installed command."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path


class CommandTests(unittest.TestCase):
    """Compare command results with independently specified cases."""

    def test_examples(self):
        """Check valid outputs and diagnostic failures through JSON and process status."""
        cases = [('deferred start',
          {'connected': '12:00:00',
           'updates': [{'at': '12:01:00', 'recording': False},
                       {'at': '12:04:00', 'recording': True},
                       {'at': '12:05:00', 'recording': True}]},
          [{'at': '12:01:00', 'status': 'not-observed', 'started': None},
           {'at': '12:04:00',
            'status': 'partial',
            'started': '12:04:00',
            'uncovered': ['12:00:00', '12:04:00']},
           {'at': '12:05:00',
            'status': 'partial',
            'started': '12:04:00',
            'uncovered': ['12:00:00', '12:04:00']}],
          None),
         ('immediate',
          {'connected': '09:00:00', 'updates': [{'at': '09:00:00', 'recording': True}]},
          [{'at': '09:00:00', 'status': 'covered', 'started': '09:00:00'}],
          None)]
        with tempfile.TemporaryDirectory() as work:
            scenario = Path(work) / "scenario.json"
            for name, payload, expected, diagnostic in cases:
                with self.subTest(case=name):
                    scenario.write_text(json.dumps(payload), encoding="utf-8")
                    result = subprocess.run(["live-audit-start-marker", scenario], capture_output=True,
                                            text=True, timeout=8)
                    if diagnostic is None:
                        self.assertEqual(result.returncode, 0, result.stderr)
                        self.assertEqual(json.loads(result.stdout), expected)
                    else:
                        self.assertEqual(result.returncode, 2)
                        self.assertEqual(result.stdout, "")
                        self.assertIn(diagnostic, result.stderr)
