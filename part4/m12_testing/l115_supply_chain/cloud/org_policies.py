"""Read-only: organization policies that apply to this
project, with what they mean for agents. Values that name
projects, folders or organizations are masked.

    python cloud/org_policies.py
"""
import json
import os
import re
import subprocess

PROJECT = os.environ["GOOGLE_CLOUD_PROJECT"]
MEANING = {
    "gcp.resourceLocations": "where resources may be created",
    "iam.managed.disableServiceAccountApiKeyCreation":
        "no API keys bound to service accounts",
    "iam.managed.disableServiceAccountCreation":
        "nobody here creates service accounts",
    "storage.uniformBucketLevelAccess":
        "buckets use IAM only, no object ACLs",
    "compute.trustedImageProjects":
        "VMs only from approved images",
    "compute.disableGuestAttributesAccess":
        "no VM guest attributes",
    "discoveryengine.managed.disableCustomMcpServerConnector":
        "Gemini Enterprise: no custom MCP connectors",
}


def gcloud(*args):
    out = subprocess.run(["gcloud", *args, "--format=json"],
                         capture_output=True, text=True,
                         check=True).stdout
    return json.loads(out or "[]")


def mask(text):
    text = text.replace(PROJECT, "<project>")
    return re.sub(r"(projects|folders|organizations)/[\w-]+",
                  r"\1/<id>", text)


def summary(policy):
    rules = policy.get("spec", {}).get("rules", [])
    parts = []
    for rule in rules:
        if "enforce" in rule:
            parts.append("enforced" if rule["enforce"]
                         else "NOT enforced")
        if rule.get("allowAll"):
            parts.append("allows ALL values")
        if rule.get("denyAll"):
            parts.append("denies all values")
        values = rule.get("values", {})
        for key in ("allowedValues", "deniedValues"):
            if values.get(key):
                parts.append(f"{key[:-6]}: "
                             + ", ".join(values[key][:3]))
    if "dryRunSpec" in policy:
        parts.append("plus a dry-run spec")
    return mask("; ".join(parts) or "inherited default")


def main():
    listed = gcloud("org-policies", "list",
                    f"--project={PROJECT}")
    print(f"policies set for <project>: {len(listed)}\n")
    for item in listed:
        name = item["constraint"].split("/")[-1]
        eff = gcloud("org-policies", "describe", name,
                     f"--project={PROJECT}", "--effective")
        print(f"{name}\n  means: {MEANING.get(name, '-')}"
              f"\n  effective: {summary(eff)}")


if __name__ == "__main__":
    main()
