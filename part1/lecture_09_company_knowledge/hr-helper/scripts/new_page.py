"""A new page for the handbook. When does the helper know it? And what about the old rule?"""

import shutil

from library.build import build
from library.search import search
from library.split import FOLDER

QUESTION = "How much do you pay for my gym?"
NEW, OLD = FOLDER / "sports.md", FOLDER / "work_and_pay.md"
old_text = OLD.read_text()


def show(title: str) -> None:
    print(title)
    for row in search(QUESTION, how_many=2):
        print(f"   {row['score']:.3f}  {row['source']}")


try:
    show("1. before")
    shutil.copy("inbox/sports.md", NEW)
    show("2. the new page is in the folder")
    build()
    show("3. the library is built again")
    OLD.write_text(old_text.split("## 8. The gym")[0])
    build()
    show("4. the old rule is out, and built again")
finally:                                # clean up, so that you can run it again
    NEW.unlink(missing_ok=True)
    OLD.write_text(old_text)
    build()
