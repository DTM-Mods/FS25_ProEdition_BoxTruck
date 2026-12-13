"""Explicit packaging entry point; all ZIP creation uses the shared FS25 builder."""
from pathlib import Path
import subprocess
import sys
ROOT = Path(__file__).resolve().parent.parent
if __name__ == "__main__":
    builder = ROOT.parent / "Library/_FS25Knowledge/tools/build_zip.py"
    destination = ROOT.parent.parent / "Local_testing/FS25_BoxTruck_ProEdition.zip"
    subprocess.run([sys.executable, "-I", str(builder), str(ROOT), str(destination)], check=True)
