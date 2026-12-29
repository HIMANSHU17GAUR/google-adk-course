"""Changes an amount into euros: python to_euro.py --amount 120 --currency CHF --month 2027-01"""

import argparse
import sys
from decimal import Decimal, InvalidOperation

RATES = {  # euros for one unit, from the list of the bank
    "2026-12": {"CHF": "1.07", "GBP": "1.15", "CZK": "0.041"},
    "2027-01": {"CHF": "1.06", "GBP": "1.16", "CZK": "0.040"},
}

parser = argparse.ArgumentParser()
parser.add_argument("--amount", required=True)
parser.add_argument("--currency", required=True)
parser.add_argument("--month", required=True)
args = parser.parse_args()

try:
    amount = Decimal(args.amount)
except InvalidOperation:
    sys.exit(f"I can't read the amount {args.amount}. Write only digits and one point, for example 1234.50")

rate = RATES.get(args.month, {}).get(args.currency.upper())
if rate is None:
    sys.exit(f"There is no rate for {args.currency} in {args.month}. Don't guess. Nora has to add it to the list.")

euros = (amount * Decimal(rate)).quantize(Decimal("0.01"))
print(f"{amount} {args.currency.upper()} x {rate} = {euros} euros")
