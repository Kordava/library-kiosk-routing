"""Verify library-kiosk-routing through the installed command."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path


class CommandTests(unittest.TestCase):
    """Compare command results with independently specified cases."""

    def test_examples(self):
        """Check valid outputs and diagnostic failures through JSON and process status."""
        cases = [('skip and return',
          {'group': ['oak', 'ash', 'elm'],
           'actions': [['dispatch'],
                       ['dispatch'],
                       ['offline', 'ash'],
                       ['dispatch'],
                       ['dispatch'],
                       ['online', 'ash'],
                       ['dispatch'],
                       ['dispatch']]},
          {'routes': ['oak', 'ash', 'elm', 'oak', 'ash', 'elm'],
           'availability': [{'excluded': ['ash']}, {'excluded': []}],
           'handled': {'oak': 2, 'ash': 2, 'elm': 2}},
          None),
         ('none',
          {'group': ['oak'], 'actions': [['offline', 'oak'], ['dispatch']]},
          {'routes': [None], 'availability': [{'excluded': ['oak']}], 'handled': {'oak': 0}},
          None)]
        with tempfile.TemporaryDirectory() as work:
            scenario = Path(work) / "scenario.json"
            for name, payload, expected, diagnostic in cases:
                with self.subTest(case=name):
                    scenario.write_text(json.dumps(payload), encoding="utf-8")
                    result = subprocess.run(["library-kiosk-routing", scenario], capture_output=True,
                                            text=True, timeout=8)
                    if diagnostic is None:
                        self.assertEqual(result.returncode, 0, result.stderr)
                        self.assertEqual(json.loads(result.stdout), expected)
                    else:
                        self.assertEqual(result.returncode, 2)
                        self.assertEqual(result.stdout, "")
                        self.assertIn(diagnostic, result.stderr)
