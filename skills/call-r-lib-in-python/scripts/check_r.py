"""Probe embedded R and requested namespaces in the application's Python environment."""
import argparse
import sys


def main():
  parser = argparse.ArgumentParser(description=__doc__)
  parser.add_argument("packages", nargs="*", help="R package names")
  args = parser.parse_args()
  try:
    from rpy2.robjects import r

    print(r("R.version.string")[0])
    print("R_HOME", r("R.home()")[0])
    print("Libraries", *r(".libPaths()"))
    missing = []
    for name in dict.fromkeys(args.packages):
      if r["requireNamespace"](name, quietly=True)[0]:
        print(name, r["as.character"](r["packageVersion"](name))[0])
      else:
        missing.append(name)
    if missing:
      sys.exit("Cannot load R namespaces: " + ", ".join(missing))
  except (ImportError, OSError, RuntimeError, ValueError) as error:
    sys.exit(f"Embedded R check failed in {sys.executable}: {error}")


if __name__ == "__main__":
  main()
