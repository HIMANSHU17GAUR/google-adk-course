"""How far can we trust a judge? Only arithmetic, no model."""

ANSWERS = 10_000


def judged(wrong, catches, false_alarm):
    """(findings, how many of them are really wrong)"""
    real = round(ANSWERS * wrong * catches)
    false = round(ANSWERS * (1 - wrong) * false_alarm)
    return real + false, real


if __name__ == "__main__":
    print(f"calculated, for {ANSWERS:,} answers")
    print("wrong   judge   false    it      really   of 100")
    print("answers finds   alarms   finds   wrong    findings")
    for wrong, catches, alarm in (
        (0.01, 0.90, 0.05),
        (0.01, 0.90, 0.01),
        (0.05, 0.90, 0.05),
        (0.01, 0.00, 0.00),
    ):
        found, real = judged(wrong, catches, alarm)
        share = f"{real / found:.0%}" if found else "-"
        print(
            f"{wrong:<8.0%}{catches:<8.0%}{alarm:<9.0%}"
            f"{found:<8}{real:<9}{share}"
        )
