"""A security dashboard from the security log: what a person
on duty looks at first. One self-contained HTML page (no
libraries, no network), plus a short summary here.

    python dashboard.py                 the simulated day
    python dashboard.py runs/security.jsonl
"""
import html
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

from detect import RUNS, detect

OUT = RUNS / "dashboard.html"
OUTCOMES = [("ok", "#257de0"), ("waiting", "#f47230"),
            ("blocked", "#00b894"), ("error", "#6a4ce2")]
SEVERITY = {"high": ("#dc3c3d", "#fff", "High"),
            "medium": ("#f18a59", "#0b0b0b", "Medium"),
            "low": ("#fbb315", "#0b0b0b", "Low")}


def load(path):
    return [json.loads(x)
            for x in Path(path).read_text().splitlines()]


def numbers(rows, alerts):
    runs = {r["invocation"] for r in rows}
    results = [r for r in rows if r["event"] == "tool.result"]
    stopped = sum(r["outcome"] != "ok" for r in results)
    guard = sum(r["event"] == "guard.block" for r in rows)
    high = sum(a[1] == "high" for a in alerts)
    return [("Requests", len(runs)),
            ("Tool calls", len(results)),
            ("Stopped or held", stopped),
            ("Model Armor blocks", guard),
            ("Alerts", f"{len(alerts)} ({high} high)")]


def per_hour(rows):
    """Requests per hour, empty hours included."""
    hours = Counter(datetime.fromisoformat(r["time"]).replace(
        minute=0, second=0, microsecond=0)
        for r in rows if r["event"] == "run.start")
    first, last = min(hours), max(hours)
    out = []
    while first <= last:
        out.append((first.isoformat()[:13], hours[first]))
        first += timedelta(hours=1)
    return out


def outcomes(rows):
    table = defaultdict(Counter)
    for r in rows:
        if r["event"] == "tool.result":
            table[r["tool"]][r["outcome"]] += 1
    return sorted(table.items(),
                  key=lambda kv: -sum(kv[1].values()))


def refunds(rows):
    asked = Counter()
    for r in rows:
        m = (r["event"] == "tool.call"
             and r["tool"] == "refund"
             and re.search(r'"amount": (\d+)', r["args"]))
        if m:
            asked[r["user"]] += int(m[1])
    return asked.most_common()


def hour_chart(hours, alerts):
    worst = {}
    for time, severity, *_ in alerts:
        h = time[:13]
        if h not in worst or severity == "high":
            worst[h] = severity
    top = max(n for _, n in hours)
    w = 1280 / len(hours)
    bars = []
    for i, (h, n) in enumerate(hours):
        x, bh = i * w + 40, 150 * n / top
        bars.append(
            f'<rect x="{x + 3:.0f}" y="{180 - bh:.0f}" '
            f'width="{w - 6:.0f}" height="{bh:.0f}" rx="4" '
            f'fill="#257de0"><title>{h[11:]}:00 - {n} '
            f'requests</title></rect>'
            f'<text x="{x + w / 2:.0f}" '
            f'y="198" class="tick">{h[11:]}</text>')
        if h in worst:
            color, ink, label = SEVERITY[worst[h]]
            bars.append(
                f'<text x="{x + w / 2:.0f}" '
                f'y="{170 - bh:.0f}"'
                f' class="flag" fill="{color}">&#9650; '
                f'{label}</text>')
    return (f'<svg viewBox="0 0 1340 205" class="chart">'
            f'<line x1="40" x2="1320" y1="180" y2="180" '
            f'class="axis"/>{"".join(bars)}</svg>')


def outcome_chart(table):
    top = max(sum(c.values()) for _, c in table)
    rows = []
    for i, (tool, counts) in enumerate(table):
        y, x = i * 30 + 26, 170
        rows.append(f'<text x="160" y="{y + 14}" '
                    f'class="name">{tool}</text>')
        for outcome, color in OUTCOMES:
            n = counts.get(outcome, 0)
            if n:
                width = max(560 * n / top - 2, 3)
                rows.append(
                    f'<rect x="{x:.0f}" y="{y}" width="'
                    f'{width:.0f}" height="20" rx="4" '
                    f'fill="{color}"><title>{tool}: {n} '
                    f'{outcome}</title></rect>')
                x += width + 2
        rows.append(f'<text x="{x + 8:.0f}" y="{y + 14}" '
                    f'class="val">{sum(counts.values())}'
                    '</text>')
    key = "".join(
        f'<span><i style="background:{c}"></i>{o}</span>'
        for o, c in OUTCOMES)
    return (f'<div class="key">{key}</div><svg viewBox="0 0 '
            f'760 {len(table) * 30 + 30}" class="chart">'
            f'{"".join(rows)}</svg>')


def refund_chart(asked, alerts):
    flagged = {a[2] for a in alerts
               if a[3] == "refund volume"}
    top = max(n for _, n in asked) or 1
    rows = []
    for i, (user, total) in enumerate(asked):
        y = i * 30 + 6
        width = 380 * total / top
        flag = ' <tspan class="warn">&#9650; alert</tspan>' \
            if user in flagged else ""
        rows.append(
            f'<text x="70" y="{y + 14}" class="name">{user}'
            f'</text><rect x="80" y="{y}" '
            f'width="{width:.0f}" '
            f'height="20" rx="4" fill="#257de0"/><text x="'
            f'{width + 88:.0f}" y="{y + 14}" class="val">'
            f'Rs {total:,}{flag}</text>')
    return (f'<svg viewBox="0 0 600 {len(asked) * 30 + 10}" '
            f'class="chart">{"".join(rows)}</svg>')


def alert_table(alerts):
    rows = []
    for time, severity, user, name, why in alerts:
        color, ink, label = SEVERITY[severity]
        rows.append(
            f'<tr><td>{time.replace("T", " ")}</td><td><b '
            f'style="background:{color};color:{ink}">{label}'
            f'</b></td><td>{user}</td><td>{html.escape(why)}'
            f'</td></tr>')
    return ('<table><tr><th>Time</th><th>Severity</th><th>'
            'User</th><th>What fired</th></tr>'
            + "".join(rows) + "</table>")


STYLE = """
body{margin:0;
 font:15px/1.4 -apple-system,'Segoe UI',sans-serif;
 background:#f6f6f4;color:#191919}
main{max-width:1340px;margin:0 auto;padding:22px 30px}
h1{font-size:22px;margin:0 0 4px}
h2{font-size:15px;margin:0 0 8px}
.sub{color:#666;margin-bottom:16px}
.tiles{display:flex;gap:12px;margin-bottom:14px}
.tile{flex:1;background:#fff;border-radius:10px;
 padding:12px 16px}
.tile b{display:block;font-size:26px}.tile span{color:#666}
.card{background:#fff;border-radius:10px;padding:14px 18px;
 margin-bottom:14px}.row{display:flex;gap:14px}
.row .card{flex:1}
.chart{width:100%;height:auto}.axis{stroke:#ccc}
.tick{font-size:12px;fill:#666;text-anchor:middle}
.flag{font-size:12px;font-weight:600;text-anchor:middle}
.name{font-size:13px;fill:#191919;text-anchor:end}
.val{font-size:13px;fill:#666}
.warn{fill:#b4361f;font-weight:600}
.key span{margin-right:14px;color:#666;font-size:13px}
.key i{display:inline-block;width:10px;height:10px;
 border-radius:3px;margin-right:5px}
table{border-collapse:collapse;width:100%;font-size:14px}
td,th{text-align:left;padding:6px 8px;
 border-bottom:1px solid #eee}
th{color:#666;font-weight:500}
td b{padding:2px 8px;border-radius:6px;font-size:12px}
"""


def page(path, rows, alerts):
    tiles = "".join(f'<div class="tile"><b>{v}</b><span>{k}'
                    f'</span></div>'
                    for k, v in numbers(rows, alerts))
    day = rows[0]["time"][:10]
    if Path(path).name == "day.jsonl":
        day += " &middot; simulated traffic"
    return f"""<!DOCTYPE html><html><head>
<meta charset="utf-8">
<title>Back-office agent: security</title>
<style>{STYLE}</style>
</head><body><main><h1>Back-office agent: security</h1>
<div class="sub">{day} &middot; from {Path(path).name}:
 events and decisions, no message content</div>
<div class="tiles">{tiles}</div>
<div class="card"><h2>Requests per hour, with alerts</h2>
{hour_chart(per_hour(rows), alerts)}</div>
<div class="row"><div class="card"><h2>Tool outcomes</h2>
{outcome_chart(outcomes(rows))}</div>
<div class="card"><h2>Refunds asked for, by person</h2>
{refund_chart(refunds(rows) or [("none", 0)], alerts)}</div>
</div><div class="card"><h2>Alerts</h2>{alert_table(alerts)}
</div></main></body></html>"""


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    path = args[0] if args else RUNS / "day.jsonl"
    rows, alerts = load(path), detect(path, tuned=True)
    OUT.write_text(page(path, rows, alerts))
    for name, value in numbers(rows, alerts):
        print(f"{name:<20}{value}")
    busiest = max(per_hour(rows), key=lambda kv: kv[1])
    print(f"{'busiest hour':<20}{busiest[0][11:]}:00 "
          f"({busiest[1]} requests)")
    print(f"\nwrote {OUT.relative_to(RUNS.parent)}")


if __name__ == "__main__":
    main()
