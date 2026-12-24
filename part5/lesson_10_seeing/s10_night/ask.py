"""A very small Logs Explorer for a file with JSON lines.

python ask.py FILE tool=check_rooms outcome!=ok "ms>1000"
python ask.py FILE outcome=error by=tool        (or by=ten)
python ask.py FILE chat=6580fd6a show=time,message,ms
"""

import json
import re
import sys
from collections import Counter
from operator import eq, ge, gt, le, lt, ne

ROWS = 11  # what fits on one page
TIME = ("minute", "ten")  # sorted by the clock, not by number
TEST = re.compile(r"(\w+)(!=|>=|<=|=|>|<)(.*)")
SIGNS = {"=": eq, "!=": ne, ">": gt, "<": lt, ">=": ge, "<=": le}


def read(path):
    """The lines, with short names for the long cloud names."""
    for text in open(path):
        line = json.loads(text)
        line = {k.rsplit("/")[-1]: v for k, v in line.items()}
        line["trace"] = line.get("trace", "").rsplit("/")[-1]
        line["minute"] = line["time"][11:16]
        line["ten"] = line["time"][11:15] + "0"  # ten minutes
        yield line


def fits(line, test):
    """Does this line pass one test, such as ms>1000?"""
    key, sign, wanted = TEST.fullmatch(test).groups()
    found = line.get(key)
    if found is None:  # this line has no such fact
        return sign == "!="
    wanted = type(found)(wanted)  # a number, or a text
    return SIGNS[sign](found, wanted)


def search(path, tests):
    return [
        line
        for line in read(path)
        if all(fits(line, test) for test in tests)
    ]


def table(lines, keys):
    """The columns are as wide as they must be."""
    cells = [
        [str(line.get(k, "-")) for k in keys] for line in lines
    ]
    wide = [max(map(len, column)) for column in zip(keys, *cells)]
    for row in [keys, *cells[:ROWS]]:
        text = "  ".join(c.ljust(w) for c, w in zip(row, wide))
        print(text.rstrip())
    if len(cells) > ROWS:
        print(f"... and {len(cells) - ROWS} more")


def groups(lines, keys):
    """How many lines are there for each value?"""
    names = [
        "  ".join(str(line.get(key, "-")) for key in keys)
        for line in lines
    ]
    rows = Counter(names).most_common()
    for name, times in sorted(rows) if keys[0] in TIME else rows:
        print(f"{times:>6}  {name}")


def main(path, *words):
    """by= and show= say what to print; the rest are tests."""
    how, tests = {}, []
    for word in words:
        key, _, value = word.partition("=")
        if key in ("by", "show"):
            how[key] = value.split(",")
        else:
            tests.append(word)
    lines = search(path, tests)
    if "by" in how:
        groups(lines, how["by"])
    else:
        table(lines, how.get("show", ["minute", "message", "ms"]))


if __name__ == "__main__":
    main(*sys.argv[1:])
