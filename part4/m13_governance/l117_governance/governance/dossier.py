"""The agent dossier: one document an auditor can read,
built from the code and the registers, never typed by hand,
with a manifest of hashes for every piece of evidence.

    python -m governance.dossier backoffice.agent_m13
"""
import hashlib
import json
import sys
from datetime import date

import yaml

from .evidence import controls, status, test_results
from .inventory import HOME, build
from .policy_check import APPROVALS, violations
from .tiers import APPROVERS, MONTHS, check, tier

SOURCES = ["governance/registry.yaml",
           "governance/approvals.yaml",
           "governance/models.yaml", "governance/rules.yaml",
           "governance/controls.yaml"]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(module, approvals=APPROVALS):
    entry = next(e for e in build()[0]
                 if e["module"] == module)
    level, why = tier(entry)
    approval = check(entry, level, approvals,
                     date.today())[1]
    model = yaml.safe_load((HOME / "governance" /
                            "models.yaml").read_text())
    m = model.get(entry["model"], {})
    short = module.split(".")[-1]
    broken = [r for a, r, _ in violations() if a == short]
    results = test_results()
    out = [f"# Agent dossier: {entry['name']}",
           f"Built {date.today()} from the code and the "
           "registers. Do not edit by hand.", "",
           "## 1. Identity",
           f"- module {module}, status {entry['status']}",
           f"- fingerprint {entry['fingerprint']}, source "
           f"{entry['source']}",
           f"- owner {entry['owner']}; business owner "
           f"{entry['business_owner']}",
           f"- purpose: {entry['purpose']} Users: "
           f"{entry['users']}.", "",
           "## 2. What it can do"]
    out += [f"- {t['name']}: {t['capability']}; a person "
            f"approves: {t['approval']}"
            for t in entry["tools"]]
    out += ["", "## 3. Risk and approval",
            f"- tier {level}: {', '.join(why)}",
            f"- needs {', '.join(APPROVERS[level])}, for at "
            f"most {MONTHS[level]} months",
            f"- approval now: {approval}", "",
            "## 4. Model",
            f"- {entry['model']}: approved for {m.get('use')}"
            f" by {m.get('approved_by')}, review "
            f"{m.get('review')}", "",
            "## 5. Controls and their evidence",
            f"- plugins: {', '.join(entry['plugins'])}"]
    out += [f"- {c['id']} {c['control']}: "
            f"{status(c, results)[0]}" for c in controls()
            if c["module"] < 13]
    out += ["", "## 6. Policy check",
            f"- {', '.join(broken) or 'no violations'}", "",
            "## 7. Known limitations"]
    out += [f"- {x}" for x in entry.get("limitations", [])]
    gate = HOME / "runs" / "gate_m13.json"
    if gate.exists():
        ship = json.loads(gate.read_text())["ship"]
        out += ["", "## 8. Release gate",
                f"- {'ship it' if ship else 'BLOCKED'}"]
    return short, "\n".join(out) + "\n"


def save(module, approvals=APPROVALS):
    """Write the dossier and its manifest; return the text
    and the dossier's hash."""
    short, text = write(module, approvals)
    runs = HOME / "runs"
    runs.mkdir(exist_ok=True)
    doc = runs / f"dossier_{short}.md"
    doc.write_text(text)
    files = [doc, HOME / f"{module.replace('.', '/')}.py"]
    files += [HOME / s for s in SOURCES]
    manifest = {str(f.relative_to(HOME)): sha(f)
                for f in files}
    (runs / f"dossier_{short}.manifest.json").write_text(
        json.dumps(manifest, indent=1))
    return text, len(manifest), sha(doc)


def main():
    module = sys.argv[1] if len(sys.argv) > 1 \
        else "backoffice.agent_m13"
    text, files, digest = save(module)
    print(text)
    print(f"manifest: {files} files hashed; dossier sha256 "
          f"{digest[:16]}")


if __name__ == "__main__":
    main()
