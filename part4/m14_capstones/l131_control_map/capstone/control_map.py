"""The control map on one page: every control of part 4,
placed in its layer, with its evidence state right now.
Writes runs/control_map.html. No model.

    python -m capstone.control_map
"""
import html
from datetime import date

from governance.evidence import HOME, controls, status
from governance.evidence import test_results

LAYERS = [
    ("1 Who is asking", ["C05", "C06"]),
    ("2 What comes in", ["C02", "C04"]),
    ("3 The model", ["C22", "C08"]),
    ("4 What it does", ["C01", "C07", "C09", "C10"]),
    ("5 What goes out", ["C03", "C26"]),
    ("6 While it runs", ["C11", "C12", "C13", "C14"]),
    ("7 Proof before release", ["C15", "C16", "C17", "C18",
                                "C19"]),
    ("8 Governance", ["C20", "C21", "C23", "C24", "C25"]),
]
PLATFORM = ["Agent Identity", "VPC Service Controls",
            "Agent Gateway", "Cloud Audit Logs"]
STYLE = """body{font:15px system-ui;margin:24px;color:#1f2328}
h1{font-size:22px;margin:0 0 4px}.sub{color:#59636e}
.row{display:grid;grid-template-columns:210px 1fr;gap:12px;
border-top:1px solid #d1d9e0;padding:10px 0}
.layer{font-weight:600}.chips{display:flex;flex-wrap:wrap;
gap:8px}.chip{border-radius:8px;padding:6px 10px;
border:1px solid}.proven{background:#dafbe1;
border-color:#1a7f37}.built{background:#fff8c5;
border-color:#9a6700}.platform{background:#f6f8fa;
border-color:#818b98}.m{color:#59636e;font-size:13px}"""


def chip(cls, label, note):
    return (f'<span class="chip {cls}">{html.escape(label)}'
            f' <span class="m">{html.escape(note)}</span>'
            '</span>')


def main():
    register = {c["id"]: c for c in controls()}
    results = test_results()
    count = {"proven": 0, "built": 0}
    rows = []
    for layer, ids in LAYERS:
        chips = []
        for cid in ids:
            c = register[cid]
            state = status(c, results)[0]
            count[state] = count.get(state, 0) + 1
            mark = "proven by tests" if state == "proven" \
                else "built, no test"
            chips.append(chip(state, c["control"],
                              f"M{c['module']} · {mark}"))
        rows.append((layer, chips))
    rows.append(("Around the agent", [
        chip("platform", p, "M10 · cloud")
        for p in PLATFORM]))
    body = "".join(
        f'<div class="row"><div class="layer">{layer}</div>'
        f'<div class="chips">{"".join(c)}</div></div>'
        for layer, c in rows)
    head = (f"<!doctype html><meta charset=utf-8><title>"
            f"Control map</title><style>{STYLE}</style>"
            f"<h1>Control map: the capstone agent</h1>")
    page = (f"{head}<p class=sub>{date.today()} · "
            f"{count['proven']} proven, {count['built']} "
            f"built without a test</p>{body}")
    out = HOME / "runs" / "control_map.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(page)
    print(f"{count['proven']} proven, {count['built']} "
          f"built; written to {out.relative_to(HOME)}")


if __name__ == "__main__":
    main()
