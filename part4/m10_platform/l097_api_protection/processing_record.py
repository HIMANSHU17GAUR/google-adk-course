"""A record of processing for the back-office agent, made
from our own data map and settings: the document GDPR
(Article 30) and India's DPDP Act expect you to be able to
produce. Printed, and saved to runs/processing_record.md.

    python processing_record.py
"""
from pathlib import Path

from backoffice import armor, data_map, sdp

RECORD = [
    ("Purpose", "staff back office: orders, refunds, "
     "customer emails, supplier prices"),
    ("People", "customers; staff (users of the agent)"),
    ("Data", ", ".join(f"{f.split('.')[1]} ({c})" for f, c in
                       data_map.FIELDS.items()
                       if f.startswith("customer."))),
    ("Lawful basis", "contract with the customer; legitimate "
     "interest for fraud checks (confirm with counsel)"),
    ("Processors", "Google Cloud: Gemini on Vertex AI, Model "
     f"Armor ({armor.LOCATION}), Sensitive Data Protection "
     f"({sdp.LOCATION})"),
    ("Model sees", "minimised fields; pseudonyms for names, "
     "emails, phones (lesson 62)"),
    ("Retention", "sessions 30 days; memory per user, "
     "contact details removed; logs without content"),
    ("Rights", "access and erasure: forget_customer.py "
     "(lesson 67)"),
    ("Security", "identity per tool (module 5), secrets in "
     "Secret Manager, keys in KMS (module 6)"),
]


def main():
    lines = ["| Item | Detail |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in RECORD]
    out = Path("runs/processing_record.md")
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(lines) + "\n")
    for k, v in RECORD:
        print(f"{k:<14}{v}")
    print(f"\nsaved {out}")


if __name__ == "__main__":
    main()
