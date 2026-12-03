"""Build the Windows add-on from this checkout and a staged x64 capture reader."""
import argparse
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("reader", type=Path, help="Extracted bin/win64 reader directory")
parser.add_argument("output", type=Path, help="New add-on ZIP")
args = parser.parse_args()
source = Path(__file__).resolve().parents[1] / "blender" / "MapsModelsImporter"
helpers = ("meshdata.py", "profiling.py", "rdutils.py")
for name in ("python.exe", "python311.dll", "python311.zip", "python311._pth",
             "renderdoc.pyd", "renderdoc.dll", "numpy/__init__.py", "Python-LICENSE.txt"):
    if not (args.reader / name).is_file():
        parser.error(f"Missing reader component: {name}")

with ZipFile(args.output, "x", ZIP_DEFLATED) as archive:
    for path in sorted(source.iterdir()):
        if path.is_file() and path.suffix in {".py", ".md", ".txt"}:
            archive.write(path, f"MapsModelsImporter/{path.name}")
    for name in ("README.md", "Licenses.txt"):
        if not (source / name).exists():
            archive.write(source.parents[1] / name, f"MapsModelsImporter/{name}")
    for path in sorted(args.reader.rglob("*")):
        name = path.relative_to(args.reader)
        if path.is_file() and "__pycache__" not in name.parts and name.as_posix() not in helpers:
            archive.write(path, f"MapsModelsImporter/bin/win64/{name.as_posix()}")
    for name in helpers:
        archive.write(source / name, f"MapsModelsImporter/bin/win64/{name}")
