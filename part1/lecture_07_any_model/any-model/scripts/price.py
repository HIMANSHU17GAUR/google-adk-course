"""What does a month cost? 50,000 tickets, and three plans."""

TICKETS = 50_000
PER_1000 = {  # dollars, measured in our exam
    "gpt-oss 120B": 0.15,
    "3.5 Flash-Lite": 0.88,
    "3.8 Flash": 3.31,
    "Neon": 9.92,
}
PLANS = {
    "everything to Neon": {"Neon": 1.0},
    "everything to 3.8 Flash": {"3.8 Flash": 1.0},
    "90 % small, 10 % Neon": {"3.5 Flash-Lite": 0.9, "Neon": 0.1},
}
for plan, parts in PLANS.items():
    month = sum(share * PER_1000[model] for model, share in parts.items()) * TICKETS / 1000
    print(f"{plan:26} {month:8.2f} $ a month")
