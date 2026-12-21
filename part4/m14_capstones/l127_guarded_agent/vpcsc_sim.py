"""A teaching simulator of VPC Service Controls decisions: one
perimeter around the agent's projects, eight requests, then
the same requests with an egress rule and in dry-run mode.
The real service checks far more; the shape is the same.

    python vpcsc_sim.py
"""
from dataclasses import dataclass, field

INSIDE = {"agents-prod", "analytics-prod"}
RESTRICTED = {"aiplatform", "bigquery", "storage"}
ACCESS_LEVELS = {"corp-network": {"203.0.113.0/24"}}
INGRESS = [{"identity": "ci-deployer",
            "service": "aiplatform"}]


@dataclass
class Request:
    who: str           # identity making the call
    source: str        # agent-runtime, internet, IP range
    service: str       # aiplatform, bigquery, storage, web
    project: str       # project that owns the target resource
    data_to: str = ""  # project that receives data, if any
    label: str = ""


@dataclass
class Perimeter:
    egress: list = field(default_factory=list)
    dry_run: bool = False


def violation(p, r):
    """None if allowed, else a VPC-SC style reason."""
    inside_caller = r.source == "agent-runtime"
    if r.service == "web":
        return "no internet path (needs PSC-I + proxy)" if \
            inside_caller else None
    if r.service not in RESTRICTED or r.project not in INSIDE:
        if inside_caller and r.project not in INSIDE:
            return check_egress(p, r)
        return None
    if not inside_caller:
        level = any(r.source in ips
                    for ips in ACCESS_LEVELS.values())
        rule = any(g["identity"] == r.who and
                   g["service"] == r.service for g in INGRESS)
        if not (level or rule):
            return "NO_MATCHING_ACCESS_LEVEL"
    if r.data_to and r.data_to not in INSIDE:
        return check_egress(p, r)
    return None


def check_egress(p, r):
    target = r.data_to or r.project
    for rule in p.egress:
        if rule == (r.who, r.service, target):
            return None
    return "RESOURCES_NOT_IN_SAME_SERVICE_PERIMETER"


REQUESTS = [
    Request("agent", "agent-runtime", "aiplatform",
            "agents-prod", label="agent calls Gemini"),
    Request("agent", "agent-runtime", "bigquery",
            "analytics-prod", label="agent reads sales"),
    Request("agent", "agent-runtime", "bigquery",
            "analytics-prod", data_to="partner-share",
            label="agent exports to partner bucket"),
    Request("agent", "internet", "aiplatform", "agents-prod",
            label="stolen agent key, from home"),
    Request("dev-arjun", "203.0.113.0/24", "aiplatform",
            "agents-prod", label="developer at the office"),
    Request("ci-deployer", "internet", "aiplatform",
            "agents-prod", label="CI deploys a new version"),
    Request("agent", "agent-runtime", "web", "-",
            label="agent fetches a public page"),
    Request("agent", "agent-runtime", "storage",
            "personal-gmail", label="agent writes elsewhere"),
]


def show(title, p):
    print(f"\n=== {title}")
    for r in REQUESTS:
        why = violation(p, r)
        if why is None:
            verdict = "ALLOW"
        elif p.dry_run:
            verdict = f"ALLOW, logged: {why}"
        else:
            verdict = f"DENY {why}"
        print(f"  {r.label:<33}{verdict}")


def main():
    show("perimeter, enforced", Perimeter())
    rule = ("agent", "bigquery", "partner-share")
    show("plus one egress rule", Perimeter(egress=[rule]))
    show("dry-run mode", Perimeter(dry_run=True))


if __name__ == "__main__":
    main()
