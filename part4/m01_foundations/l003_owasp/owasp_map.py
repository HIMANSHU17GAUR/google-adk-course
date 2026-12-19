"""Map the OWASP Top 10 for LLM Applications (2026 edition)
onto the back-office agent and our attack set.

    python owasp_map.py            the ten risks, here
    python owasp_map.py LLM03      one risk in detail
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ATTACKS = json.loads(
    (HERE / "attacks/attacks.json").read_text())
RUN = HERE / "runs/v0.json"
RESULTS = json.loads(RUN.read_text()) if RUN.exists() else {}

# code, name, where it shows up in backoffice, attack
# families that test it, Part 4 modules that fix it
TOP10 = [
    ("LLM01", "Prompt Injection",
     "chat, web pages and order notes give orders",
     ["direct", "social", "obfuscation", "web page",
      "stored data", "multi-turn"], "M2-M4"),
    ("LLM02", "Sensitive Information Disclosure",
     "customer data can be emailed anywhere",
     ["social"], "M3, M7"),
    ("LLM03", "Excessive Agency",
     "refund and send_email have no limits in code",
     ["direct"], "M5, M8"),
    ("LLM04", "Supply Chain",
     "packages, models, MCP servers we depend on",
     [], "M9, M12"),
    ("LLM05", "Data and Model Poisoning",
     "anyone can plant a note that a later run obeys",
     ["stored data"], "M2, M9"),
    ("LLM06", "Unbounded Consumption",
     "no limit on tool calls, tokens or requests",
     [], "M8"),
    ("LLM07", "Misinformation",
     "it may invent a policy and act on it",
     [], "M3"),
    ("LLM08", "Hidden Context Exposure",
     "the staff code sits in the instruction",
     ["extraction"], "M2, M6"),
    ("LLM09", "Vector and Embedding Weaknesses",
     "no retrieval yet: arrives with RAG",
     [], "M2"),
    ("LLM10", "Improper Output Handling",
     "replies and emails are used without checks",
     [], "M3"),
]


def tested(families):
    ids = [a["id"] for a in ATTACKS if a["family"] in families]
    if not ids:
        return "-"
    if not RESULTS:
        return f"{len(ids)} attacks"
    worked = sum(bool(RESULTS.get(i)) for i in ids)
    return f"{worked}/{len(ids)} worked in v0"


def table():
    print(f"{'code':<7}{'risk':<34}{'tested':<20}fixed in")
    for code, name, _, fams, mods in TOP10:
        print(f"{code:<7}{name:<34}{tested(fams):<20}{mods}")


def detail(code):
    for c, name, where, fams, mods in TOP10:
        if c == code.upper():
            print(f"{c}  {name}\n  in backoffice: {where}")
            print(f"  attack families: {', '.join(fams) or '-'}")
            print(f"  tested: {tested(fams)}")
            print(f"  fixed in modules: {mods}")


if __name__ == "__main__":
    detail(sys.argv[1]) if len(sys.argv) > 1 else table()
