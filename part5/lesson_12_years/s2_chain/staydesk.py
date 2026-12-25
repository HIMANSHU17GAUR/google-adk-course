"""The chain of StayDesk, with the numbers that Google promises.

SLA pages, read on 24 December 2026. An SLA is not a forecast:
if the number is worse, you get a part of your money back.
"""

from chain import chain, show

RUN = 0.9995  # cloud.google.com/run/sla
SQL = 0.9995  # cloud.google.com/sql/sla: Enterprise edition, HA
GEMINI = 0.995  # cloud.google.com/vertex-ai/generative-ai/sla

print(f"{'calculated from the SLA pages':<49}works min. down")
show("Cloud Run", RUN)
show("Cloud SQL, with a second zone", SQL)
show("Gemini", GEMINI)
print("What does the guest get?")
show("  a full answer: all three", chain(RUN, SQL, GEMINI))
show("  or plan B when the model is gone", chain(RUN, SQL))
show("  or plan B when model or database is gone", RUN)
