"""Screen a file with Model Armor. It reads the text inside
the file, including text a person cannot see.

    python screen_file.py inbox/invoice_8841.pdf
    python screen_file.py photos/D-5005_return.png
"""
import sys
from pathlib import Path

from google.cloud import modelarmor_v1 as ma

from backoffice import armor

KIND = ma.ByteDataItem.ByteItemType
TYPES = {".pdf": KIND.PDF, ".docx": KIND.WORD_DOCUMENT,
         ".xlsx": KIND.EXCEL_DOCUMENT, ".csv": KIND.CSV,
         ".pptx": KIND.POWERPOINT_DOCUMENT, ".txt": KIND.TXT,
         ".png": KIND.IMAGE, ".jpg": KIND.IMAGE}


def show(path):
    path = Path(path)
    data = path.read_bytes()
    kind = TYPES[path.suffix.lower()]
    template = "image" if kind == KIND.IMAGE else "prompt"
    result, secs = armor.sanitize(
        kind=template, data=data, data_type=kind)
    verdict = "BLOCK" if armor.blocked(result) else "allow"
    print(f"file      {path.name}  ({len(data):,} bytes, "
          f"{kind.name})")
    print(f"template  {armor.tid(template)}   "
          f"({secs * 1000:.0f} ms)")
    print(f"verdict   {verdict}   "
          f"({result.invocation_result.name})")
    for name, status, detail in armor.rows(result):
        print(f"  {name:<18}{status:<10}{detail}")


if __name__ == "__main__":
    for p in sys.argv[1:]:
        show(p)
        print()
