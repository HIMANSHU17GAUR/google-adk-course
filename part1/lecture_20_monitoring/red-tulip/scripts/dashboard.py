"""One page with everything: python -m scripts.dashboard old.jsonl new.jsonl -> dashboard.html"""

import sys
from pathlib import Path

from scripts.alarm import LIMITS, values
from scripts.report import late, read, table

BLUE, ORANGE, RED, GREEN = "#2a78d6", "#eb6834", "#d03b3b", "#0ca30c"


def bars(title: str, old: dict, new: dict, unit="$") -> str:
    top = max([*old.values(), *new.values()]) or 1
    rows = ""
    for name in sorted(new, key=lambda n: -new[n]):
        rows += f"<tr><th>{name}</th><td>"
        for value, colour in ((old.get(name, 0), BLUE), (new[name], ORANGE)):
            rows += f'<div><i style="width:{value / top * 75:.1f}%;background:{colour}"></i>{value:.2f} {unit}</div>'
        rows += "</td></tr>"
    return f"<section><h2>{title}</h2><table>{rows}</table></section>"


def cost(lines, key) -> dict:
    return {n: r["dollars"] / max(r["answers"], 1) * 1000 for n, r in table(lines, key).items()}


def waiting(lines) -> dict:
    names = {x["tool"] for x in lines if x["what"] == "tool"}
    out = {n: late([x["seconds"] for x in lines if x.get("tool") == n], 0.95) for n in names}
    return out | {"whole answer": late([x["seconds"] for x in lines if x["what"] == "answer"], 0.95)}


def main(old_file, new_file):
    old, new = read(old_file), read(new_file)
    tiles = ""
    for (name, limit, _), value, before in zip(LIMITS, values(new), values(old)):
        bad = value > limit
        word, colour = ("ALARM", RED) if bad else ("ok", GREEN)
        tiles += (
            f'<div class="tile"><p>{name}</p><b>{value:.2f}</b>'
            f'<p><span style="color:{colour}">{word}</span>, limit {limit}, before {before:.2f}</p></div>'
        )
    page = f"""<!doctype html><meta charset="utf-8"><title>Red Tulip</title><style>
body{{font:16px system-ui;margin:32px auto;max-width:1100px;color:#0b0b0b;background:#f9f9f7}}
.row{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}}.two{{grid-template-columns:1fr 1fr}}.two section:last-child{{grid-column:1/3}}
.tile,section{{background:#fff;border:1px solid #e1e0d9;border-radius:10px;padding:14px 18px;margin-bottom:16px}}
.tile b{{font-size:40px}}.tile p{{margin:2px 0;color:#52514e}}.tile span{{font-weight:700}}h2{{font-size:18px;margin:2px 0 8px}}
table{{width:100%}}th{{text-align:left;width:120px;font-weight:500}}i{{display:inline-block;height:12px;border-radius:0 4px 4px 0;margin-right:8px}}
</style><h1>Red Tulip: the flower desk</h1>
<p><i style="width:14px;background:{BLUE}"></i>the release before
<i style="width:14px;background:{ORANGE};margin-left:18px"></i>the release of today</p>
<div class="row">{tiles}</div><div class="row two">
{bars("Dollars for 1000 answers, for each feature", cost(old, "feature"), cost(new, "feature"))}
{bars("Dollars for 1000 answers, for each customer", cost(old, "user"), cost(new, "user"))}
{bars("Seconds, 95 of 100 were quicker", waiting(old), waiting(new), "s")}</div>"""
    Path("dashboard.html").write_text(page)
    print("dashboard.html is ready")


if __name__ == "__main__":
    main(*sys.argv[1:])
