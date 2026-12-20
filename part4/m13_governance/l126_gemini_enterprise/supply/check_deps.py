"""Four supply-chain checks for an agent project: pinning,
known vulnerabilities (pip-audit), whether packages an AI
assistant suggested really exist on PyPI, and an SBOM of
this environment. Needs the network; no model.

    python -m supply.check_deps
"""
import json
import re
import subprocess
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNS = HERE.parent / "runs"
LINE = re.compile(r"^([A-Za-z0-9_.\-\[\]]+)\s*(==|>=|~=)?"
                  r"\s*([^\s;]*)(.*)$")


def entries(path):
    for raw in path.read_text().splitlines():
        line = raw.split("#")[0].strip()
        if line:
            yield LINE.match(line).groups()


def pinning(path):
    print("1. pinning")
    pinned = []
    for name, op, version, rest in entries(path):
        if op == "==" and "--hash" in rest:
            how = "pinned, with a hash"
        elif op == "==":
            how = "pinned, no hash"
            pinned.append(f"{name}=={version}")
        elif op:
            how = f"a range ({op}{version})"
        else:
            how = "not pinned at all"
        print(f"   {name:<22}{how}")
    return pinned


def audit(pinned):
    print("\n2. known vulnerabilities (pip-audit)")
    reqs = RUNS / "pinned.txt"
    reqs.write_text("\n".join(pinned) + "\n")
    run = subprocess.run(
        [sys.executable, "-m", "pip_audit", "-r", str(reqs),
         "--no-deps", "--disable-pip", "-f", "json"],
        capture_output=True, text=True)
    report = json.loads(run.stdout or '{"dependencies": []}')
    for dep in report["dependencies"]:
        found = f"   {dep['name']}=={dep['version']}: "
        ids = sorted({x["id"] for x in dep.get("vulns", [])})
        if not ids:
            print(found + "none known")
            continue
        fixes = sorted({v for x in dep["vulns"]
                        for v in x.get("fix_versions", [])})
        more = f" +{len(ids) - 2}" if len(ids) > 2 else ""
        fix = f"; fixed in {fixes[-1]}" if fixes else ""
        print(f"{found}{len(ids)} known "
              f"({', '.join(ids[:2])}{more}){fix}")


def on_pypi(name):
    url = f"https://pypi.org/pypi/{name}/json"
    try:
        with urllib.request.urlopen(url, timeout=15) as r:
            data = json.load(r)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise
    uploads = [f["upload_time_iso_8601"]
               for files in data["releases"].values()
               for f in files]
    first = min(uploads) if uploads else None
    return len(data["releases"]), first


def suggested(path):
    print("\n3. packages an assistant suggested")
    now = datetime.now(timezone.utc)
    for name, *_ in entries(path):
        found = on_pypi(name)
        if found is None:
            print(f"   {name:<26}NOT on PyPI: anyone could "
                  "register this name")
            continue
        releases, first = found
        since = datetime.fromisoformat(
            first.replace("Z", "+00:00")) if first else now
        age = (now - since).days
        print(f"   {name:<26}exists: {releases} releases, "
              f"first {age} days ago")


def sbom():
    print("\n4. SBOM of this environment (CycloneDX)")
    out = RUNS / "sbom.cdx.json"
    subprocess.run([sys.executable, "-m", "pip_audit",
                    "-f", "cyclonedx-json", "-o", str(out)],
                   capture_output=True, text=True)
    doc = json.loads(out.read_text())
    parts = doc.get("components", [])
    vulns = doc.get("vulnerabilities", [])
    hit = {a["ref"] for v in vulns
           for a in v.get("affects", [])}
    print(f"   {len(parts)} components; {len(vulns)} known "
          f"vulnerabilities in {len(hit)} of them")
    print(f"   written to {out.relative_to(HERE.parent)}")


def main():
    RUNS.mkdir(exist_ok=True)
    pinned = pinning(HERE / "requirements.example.txt")
    audit(pinned)
    suggested(HERE / "suggested.txt")
    sbom()


if __name__ == "__main__":
    main()
