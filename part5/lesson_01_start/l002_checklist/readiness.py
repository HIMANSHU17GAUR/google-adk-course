"""Score an agent folder against twelve production checks.

    python readiness.py ../l001_welcome

It reads files only: nothing is run and nothing leaves your laptop.
A pass means "there is evidence of this in the folder", not proof
that it works. That proof is what the rest of Part 5 is about.
"""
import re
import sys
from pathlib import Path

CHECKS = [   # group, question, pattern in code, file names
    ("Many users", "Conversations survive a restart",
     r"DatabaseSession|VertexAiSession|service_uri", []),
    ("Many users", "Shared data changes in one step",
     r"BEGIN IMMEDIATE|FOR UPDATE|transaction\(", []),
    ("Many users", "A repeated request is done only once",
     r"idempoten|request_id", []),
    ("Bad days", "Every outside call has a time limit",
     r"timeout\s*=|asyncio\.timeout|wait_for\(", []),
    ("Bad days", "There is a plan B when the model fails",
     r"on_model_error|fallback", []),
    ("Bad days", "Someone can switch it off quickly",
     r"kill_switch|feature_flag|AGENT_ENABLED", []),
    ("Money", "Model calls per request are limited",
     r"max_llm_calls", []),
    ("Money", "Tokens are recorded",
     r"usage_metadata|token_count", []),
    ("Seeing", "Logs can be searched by a machine",
     r"json\.dumps|JsonFormatter|google\.cloud\.logging", []),
    ("Seeing", "There is a health check",
     r"/health|/healthz|/readyz", []),
    ("Changing", "It can be built anywhere, the same way",
     None, ["Dockerfile", "requirements.lock", "uv.lock"]),
    ("Changing", "Tests run before every release",
     None, ["cloudbuild.yaml", ".github/workflows"]),
]


def main():
    folder = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    if not folder.is_dir():
        sys.exit(f"I cannot find this folder: {folder}")
    code = "\n".join(p.read_text(errors="ignore")
                     for p in folder.rglob("*.py")   # not the libraries
                     if not {".venv", "site-packages"} & set(p.parts))
    passed, group_now = 0, None
    print(f"Production readiness: {folder.resolve().name}\n")
    for group, question, pattern, files in CHECKS:
        ok = bool(pattern and re.search(pattern, code))
        ok = ok or any((folder / f).exists() for f in files)
        passed += ok
        label = group if group != group_now else ""
        group_now = group
        print(f"{label:<11} {'yes' if ok else ' no'}   {question}")
    print(f"\n{passed} of {len(CHECKS)}")
    return 0 if passed == len(CHECKS) else 1


if __name__ == "__main__":
    sys.exit(main())
