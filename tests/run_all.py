"""Runs every offline test of the mod; exit code 0 = all passed. Usage: python tests/run_all.py
Needs lupa (pip install lupa) for the script tests; the data test uses the standard library only."""
import os
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = ["test_data.py", "test_box_script.py", "test_flatbed_script.py", "test_shop_script.py", "test_dump.py"]


def main():
    failed = []
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    for name in TESTS:
        code = subprocess.call([sys.executable, os.path.join(HERE, name)], env=env)
        if code != 0:
            failed.append(name)
    print("run_all: %s" % ("FAILED: " + ", ".join(failed) if failed else "all passed"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
