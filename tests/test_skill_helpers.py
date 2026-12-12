import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


SKILLS = Path(__file__).resolve().parents[1] / "skills"


class SkillHelperTests(unittest.TestCase):
  def test_artifact_snapshot_checks_exact_names_and_bytes(self):
    with TemporaryDirectory() as tmp:
      folder = Path(tmp) / "dist"
      folder.mkdir()
      manifest = Path(tmp) / "reviewed.json"

      def run(*args):
        return subprocess.run(
          [sys.executable, SKILLS / "release-preparer/scripts/check_artifacts.py", folder, *args],
          capture_output=True, text=True,
        )

      self.assertNotEqual(run().returncode, 0)
      wheel = folder / "test.whl"
      wheel.write_bytes(b"original")
      other = folder / "test.tar.gz"
      other.write_bytes(b"source")
      result = run()
      self.assertEqual(result.returncode, 0, result.stderr)
      self.assertEqual(json.loads(result.stdout)[wheel.name], hashlib.sha256(b"original").hexdigest())
      manifest.write_text(result.stdout)
      self.assertEqual(run("--check", manifest).returncode, 0)
      wheel.write_bytes(b"modified")
      other.rename(folder / "extra")
      result = run("--check", manifest)
      self.assertEqual(result.returncode, 1)
      self.assertEqual(result.stdout.splitlines(), ["Unexpected 'extra'", "Missing 'test.tar.gz'", "Changed 'test.whl'"])
      (folder / "link").symlink_to(wheel)
      self.assertNotEqual(run().returncode, 0)

  def test_missing_bridge_fails_without_installing(self):
    result = subprocess.run(
      [sys.executable, "-I", "-S", SKILLS / "call-r-lib-in-python/scripts/check_r.py", "stats"],
      capture_output=True, text=True,
    )
    self.assertNotEqual(result.returncode, 0)
    self.assertIn("rpy2", result.stderr)
