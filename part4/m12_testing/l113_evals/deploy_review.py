"""Review deployment files before anything is deployed: two
Cloud Run services and two Agent Runtime configurations, the
first version and the reviewed one. No cloud calls.

    python deploy_review.py
"""
import json
import re
from pathlib import Path

import yaml

DEPLOY = Path(__file__).resolve().parent / "deploy"
SECRETISH = re.compile(r"KEY|SECRET|TOKEN|PASSWORD", re.I)


def cloud_run(path):
    text = path.read_text()
    svc = yaml.safe_load(text)
    notes = svc["metadata"].get("annotations", {})
    spec = svc["spec"]["template"]["spec"]
    tpl = svc["spec"]["template"].get("metadata", {})
    box = spec["containers"][0]
    found = []
    if notes.get("run.googleapis.com/ingress") == "all":
        found.append(("high", "ingress from the internet"))
    if "allUsers" in text:
        found.append(("high", "anyone may invoke (allUsers)"))
    if "@sha256:" not in box["image"]:
        found.append(("medium", "image by tag, not digest"))
    for env in box.get("env", []):
        if SECRETISH.search(env["name"]) and "value" in env:
            found.append(("high", f"plain secret: "
                                  f"{env['name']}"))
        if env["name"] == "ADK_WEB":
            found.append(("high", "ADK dev UI turned on"))
    if not spec.get("serviceAccountName"):
        found.append(("medium", "default compute identity"))
    if "limits" not in box.get("resources", {}):
        found.append(("low", "no CPU or memory limits"))
    if "binary-authorization" not in str(notes):
        found.append(("medium", "no Binary Authorization"))
    if "vpc-access-egress" not in str(tpl):
        found.append(("medium", "egress not routed via VPC"))
    return found


def agent_runtime(path):
    cfg = json.loads(path.read_text())
    found = []
    for name in cfg.get("env_vars", {}):
        if SECRETISH.search(name) and "SECRET" not in name:
            found.append(("high", f"plain secret: {name}"))
    if cfg["identity_type"] != "AGENT_IDENTITY" and not \
            cfg["service_account"]:
        found.append(("medium", "shared service agent"))
    if not cfg["encryption_spec"]:
        found.append(("low", "Google-managed keys (no CMEK)"))
    if not cfg["psc_interface_config"]:
        found.append(("medium", "default internet egress"))
    if cfg["max_instances"] > 20:
        found.append(("low", "scale-out up to 100"))
    if "laptop" in cfg.get("comment", ""):
        found.append(("medium", "deployed by hand"))
    return found


CHECKS = {".yaml": cloud_run, ".json": agent_runtime}
WEIGHT = {"high": 3, "medium": 2, "low": 1}


def main():
    rows = []
    files = [*DEPLOY.glob("*.yaml"), *DEPLOY.glob("*.json")]
    for path in sorted(files):
        found = CHECKS[path.suffix](path)
        score = sum(WEIGHT[s] for s, _ in found)
        print(f"\n{path.name}  (risk score {score})")
        for severity, what in found:
            print(f"  [{severity:<6}] {what}")
        if not found:
            print("  nothing found")
        rows.append((path.name, len(found), score))
    print(f"\n{'file':<28}{'findings':<10}risk score")
    for name, n, score in rows:
        print(f"{name:<28}{n:<10}{score}")


if __name__ == "__main__":
    main()
