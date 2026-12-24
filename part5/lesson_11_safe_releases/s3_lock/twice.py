"""Pack the same folder two times. Is it the same package?

python twice.py
"""

import hashlib
import shutil
import tempfile
import time
import zipfile
from pathlib import Path

HERE = Path(tempfile.mkdtemp())
FILES = {"agent.py": "MODEL = 1\n", "rules.txt": "Be kind.\n"}


def fresh_copy(name):
    """The same words, written again, as on a new machine."""
    folder = HERE / name
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir()
    for file, text in FILES.items():
        (folder / file).write_text(text)
    return folder


def pack(folder, date=None):
    """date: write this into the package, and not the clock."""
    box = HERE / "box.zip"
    with zipfile.ZipFile(box, "w") as out:
        for file in sorted(folder.iterdir()):
            info = zipfile.ZipInfo.from_file(file, file.name)
            if date:
                info.date_time = date
            out.writestr(info, file.read_bytes())
    return hashlib.sha256(box.read_bytes()).hexdigest()[:8]


def main():
    first = fresh_copy("laptop")
    time.sleep(3)
    second = fresh_copy("server")
    print("the same two files, written and packed twice")
    fixed = (2027, 1, 5, 0, 0, 0)
    for name, date in (("the clock", None), ("one date", fixed)):
        a, b = pack(first, date), pack(second, date)
        same = "the same" if a == b else "DIFFERENT"
        print(f"{name:<12}{a:<11}{b:<11}{same}")


if __name__ == "__main__":
    main()
