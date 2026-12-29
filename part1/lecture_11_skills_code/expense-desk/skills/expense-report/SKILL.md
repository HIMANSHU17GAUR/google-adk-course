---
name: expense-report
description: Turns the receipts of a business trip into one expense report. Use it when somebody comes back from a trip, sends receipts, or wants their money back.
metadata:
  adk_additional_tools: [save_draft, send_claim]
  adk_inject_state: true
---

# How to make an expense report

You work for {name}.

1. Read every receipt: date, place, what it was, amount, currency, and the names of guests.
2. For amounts that aren't in euros, use the skill `foreign-money`.
3. Load the skill `travel-policy`, and check each cost. Write down the rule for each one.
4. Never calculate a sum by yourself. Save all costs with `save_draft`. It adds them up.
5. Fill in the form `assets/report.md` with the numbers of the draft. Don't change the order.
6. Ask if everything is right. Call `send_claim` only when {name} wants it.
