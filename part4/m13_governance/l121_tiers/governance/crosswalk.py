"""One set of controls, four frameworks: for each part of
NIST AI RMF, ISO/IEC 42001 Annex A, Google's SAIF and the
EU AI Act, which of our controls cover it, and where the
gaps are. Gaps are mostly people and process. No model.

    python -m governance.crosswalk
"""
from collections import defaultdict

from .evidence import controls

FRAMEWORKS = {
    "nist": ("NIST AI RMF 1.0",
             ["GOVERN", "MAP", "MEASURE", "MANAGE"]),
    "iso": ("ISO/IEC 42001 Annex A",
            ["A.2 policy", "A.3 roles", "A.4 resources",
             "A.5 impact", "A.6 life cycle", "A.7 data",
             "A.8 information", "A.9 use",
             "A.10 third parties"]),
    "saif": ("Google SAIF control areas",
             ["Data", "Infrastructure", "Model",
              "Application", "Assurance", "Governance"]),
    "eu": ("EU AI Act articles",
           ["Art 4", "Art 9", "Art 10", "Art 11", "Art 12",
            "Art 13", "Art 14", "Art 15", "Art 26",
            "Art 50", "Art 72", "Art 73"]),
}
SAIF_AREA = {
    "Privacy Enhancing Technologies": "Data",
    "Model and Data Inventory Management": "Infrastructure",
    "Model and Data Access Controls": "Infrastructure",
    "Model and Data Integrity Management": "Infrastructure",
    "Input Validation and Sanitization": "Model",
    "Output Validation and Sanitization": "Model",
    "Adversarial Training and Testing": "Model",
    "Application Access Management": "Application",
    "User Transparency and Controls": "Application",
    "Agent Permissions": "Application",
    "Agent User Control": "Application",
    "Agent Observability": "Application",
    "Red Teaming": "Assurance",
    "Vulnerability Management": "Assurance",
    "Threat Detection": "Assurance",
    "Incident Response Management": "Assurance",
    "Product Governance": "Governance",
    "Risk Governance": "Governance",
    "Internal Policies and Education": "Governance",
}


def part(key, value):
    """The framework part a control's mapping points to."""
    if key == "nist":
        return value.split()[0]
    if key == "saif":
        return SAIF_AREA[value]
    for item in FRAMEWORKS[key][1]:
        if item.split()[0] == value or item == value:
            return item
    return value


def main():
    register = controls()
    for key, (title, parts) in FRAMEWORKS.items():
        hits = defaultdict(list)
        for c in register:
            if c[key] != "-":
                hits[part(key, c[key])].append(c["id"])
        print(f"\n{title}")
        for item in parts:
            ids = hits.get(item, [])
            shown = ", ".join(ids[:6]) + (
                f" +{len(ids) - 6}" if len(ids) > 6 else "")
            print(f"  {item:<20}{len(ids):>3}  "
                  f"{shown or 'GAP: people and process'}")


if __name__ == "__main__":
    main()
