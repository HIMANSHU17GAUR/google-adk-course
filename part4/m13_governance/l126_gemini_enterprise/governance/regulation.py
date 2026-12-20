"""A first regulatory triage for agent use cases: which EU
AI Act category each one falls in, and from when, plus
whether India's DPDP Act applies. Dates as of December
2026, after the Digital Omnibus (Regulation (EU) 2026/1744).
NOT legal advice: a starting point for your legal team.

    python -m governance.regulation
"""
from dataclasses import dataclass

PROHIBITED = {"emotion recognition at work",
              "social scoring", "untargeted face scraping"}
HIGH_RISK = {"hiring and promotion": "Annex III point 4",
             "credit scoring of people": "Annex III point 5",
             "access to education": "Annex III point 3",
             "insurance pricing for people":
                 "Annex III point 5"}
WHEN = {"prohibited": "applies since 2 Feb 2025",
        "high-risk": "applies from 2 Dec 2027",
        "transparency": "applies since 2 Aug 2026",
        "minimal": "only Art 4, AI literacy"}


@dataclass
class UseCase:
    name: str
    purpose: str
    talks_to_public: bool = False
    makes_media: bool = False
    personal_data_india: bool = True


def classify(case):
    if case.purpose in PROHIBITED:
        return "prohibited", "Art 5: must not be used"
    if case.purpose in HIGH_RISK:
        return "high-risk", (f"{HIGH_RISK[case.purpose]}: "
                             "Arts 9-15, deployer Art 26")
    if case.talks_to_public or case.makes_media:
        what = ("say it is an AI" if case.talks_to_public
                else "mark AI-made content")
        return "transparency", f"Art 50: {what}"
    return "minimal", "no specific duties in the Act"


CASES = [
    UseCase("Back-office assistant", "store operations"),
    UseCase("Order status chat", "customer service",
            talks_to_public=True),
    UseCase("Complaint triage", "customer service"),
    UseCase("Marketing images", "content creation",
            makes_media=True, personal_data_india=False),
    UseCase("CV screening", "hiring and promotion"),
    UseCase("Pay-later limits", "credit scoring of people"),
    UseCase("Staff mood monitor",
            "emotion recognition at work"),
]


def main():
    print(f"{'use case':<23}{'EU AI Act':<14}{'when':<26}"
          f"DPDP (India)")
    for case in CASES:
        category, why = classify(case)
        dpdp = ("yes: duties from May 2027"
                if case.personal_data_india else "no")
        print(f"{case.name:<23}{category:<14}"
              f"{WHEN[category]:<26}{dpdp}")
        print(f"{'':<23}{why}")
    print("\nNot legal advice. Ask your legal team, and "
          "check the dates again: they have changed before.")


if __name__ == "__main__":
    main()
