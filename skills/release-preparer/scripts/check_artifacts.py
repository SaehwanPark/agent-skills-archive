"""Fingerprint a flat release directory or compare it to a previously reviewed snapshot.

Save the snapshot outside the artifact directory in a fresh private location.
  python check_artifacts.py dist > reviewed.json
  python check_artifacts.py dist --check reviewed.json
"""
import argparse
import hashlib
import json
from pathlib import Path


def snapshot(directory):
  files = {}
  for path in sorted(directory.iterdir()):
    if path.is_symlink() or not path.is_file():
      raise ValueError(f"Expected a regular artifact file: {path}")
    digest = hashlib.sha256()
    with path.open("rb") as stream:
      for chunk in iter(lambda: stream.read(1024 * 1024), b""):
        digest.update(chunk)
    files[path.name] = digest.hexdigest()
  if not files:
    raise ValueError("Empty artifact directory")
  return files


def main():
  parser = argparse.ArgumentParser(description=__doc__)
  parser.add_argument("directory", type=Path)
  parser.add_argument("--check", type=Path, help="Previously saved JSON snapshot")
  args = parser.parse_args()
  try:
    actual = snapshot(args.directory)
    if args.check is None:
      print(json.dumps(actual, indent=2))
      return
    expected = json.loads(args.check.read_text(encoding="utf-8"))
    if not isinstance(expected, dict):
      raise ValueError("Expected a JSON object mapping filenames to SHA-256 hashes")
    if actual != expected:
      for name in sorted(actual.keys() | expected.keys()):
        if name not in actual:
          print("Missing", repr(name))
        elif name not in expected:
          print("Unexpected", repr(name))
        elif actual[name] != expected[name]:
          print("Changed", repr(name))
      raise SystemExit(1)
    print(f"Matched {len(actual)} artifacts")
  except (OSError, ValueError) as error:
    parser.error(str(error))


if __name__ == "__main__":
  main()
