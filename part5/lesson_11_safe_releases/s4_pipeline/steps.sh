#!/bin/bash
# The steps of our pipeline. The laptop, Cloud Build and GitHub
# all call this file, so all three do the same.
#   bash steps.sh lint | tests | gate | tag
case $1 in
lint)  python -m ruff check -n --select E9,F staydesk *.py
       ;;
tests) python -m pytest -q -p no:cacheprovider tests ;;
gate)  python gate.py ;;
tag)   echo "staydesk:$(git rev-parse --short=7 HEAD)" ;;
*)     echo "no such step: $1"; exit 2 ;;
esac
