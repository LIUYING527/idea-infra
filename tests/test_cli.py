import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class CLITest(unittest.TestCase):
    def cli(self, *args):
        return subprocess.run([sys.executable, "-m", "idea_infra", *map(str, args)], cwd=ROOT, capture_output=True, text=True)

    def test_real_demo_and_comparison(self):
        with tempfile.TemporaryDirectory() as tmp:
            folders = []
            for name in ("baseline", "variant"):
                result = self.cli("run", ROOT / f"examples/toy/{name}.json", "--output", tmp)
                self.assertEqual(result.returncode, 0, result.stderr)
                folders.append(result.stdout.strip())
                self.assertTrue((Path(folders[-1]) / "stdout.log").exists())
            result = self.cli("compare", *folders)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("| accuracy | 0.75 | 1.0 | 0.25 |", result.stdout)

    def test_failure_is_recorded_and_not_compared(self):
        with tempfile.TemporaryDirectory() as tmp:
            spec = Path(tmp) / "failure.json"
            spec.write_text(json.dumps({"command": ["{python}", "-c", "raise SystemExit(7)"]}), encoding="utf-8")
            result = self.cli("run", spec, "--output", Path(tmp) / "runs")
            self.assertEqual(result.returncode, 7)
            folder = Path(result.stdout.strip())
            self.assertEqual(json.loads((folder / "run.json").read_text())["status"], "failed")
            self.assertNotEqual(self.cli("compare", folder, folder).returncode, 0)

    def test_invalid_command_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            spec = Path(tmp) / "invalid.json"
            spec.write_text(json.dumps({"command": "echo unsafe"}), encoding="utf-8")
            self.assertNotEqual(self.cli("run", spec).returncode, 0)


if __name__ == "__main__":
    unittest.main()
