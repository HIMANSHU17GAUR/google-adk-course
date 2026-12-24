"""Same name, same version, but somebody changed the inside.

python same_name.py
"""

import hashlib
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

BOX = Path(tempfile.mkdtemp())  # our own small package shop
FILE = BOX / "hotelwords-1.0-py3-none-any.whl"
INFO = "hotelwords-1.0.dist-info/"
LOCK = BOX / "requirements.lock"


def publish(price):
    """A Python package is a zip file with a few small files."""
    with zipfile.ZipFile(FILE, "w") as box:
        box.writestr("hotelwords.py", f"PRICE = {price}\n")
        box.writestr(
            INFO + "METADATA",
            "Metadata-Version: 2.1\nName: hotelwords\n"
            "Version: 1.0\n",
        )
        box.writestr(
            INFO + "WHEEL",
            "Wheel-Version: 1.0\nTag: py3-none-any\n",
        )
        box.writestr(INFO + "RECORD", "")
    return hashlib.sha256(FILE.read_bytes()).hexdigest()


def install(line):
    """Installs into an empty folder. What is the price there?"""
    LOCK.write_text(line)
    place = BOX / "place"
    shutil.rmtree(place, ignore_errors=True)
    done = subprocess.run(
        ["uv", "pip", "install", "--no-index", "--no-cache"]
        + ["--target", place, "--find-links", BOX, "-r", LOCK],
        capture_output=True,
        text=True,
    )
    if done.returncode:
        return "REFUSED: " + done.stderr.split("Hash ")[1][:8]
    return (place / "hotelwords.py").read_text().strip()


def main():
    name = "hotelwords==1.0"
    locked = f"{name} --hash=sha256:{publish(6500)}"
    print("the lock file has   the shop gives    we get")
    for shop in ("our file", "a changed file"):
        for text, line in (
            ("the version", name),
            ("version and hash", locked),
        ):
            print(f"{text:<20}{shop:<18}{install(line)}")
        publish(65)  # the same name and version, another inside


if __name__ == "__main__":
    main()
