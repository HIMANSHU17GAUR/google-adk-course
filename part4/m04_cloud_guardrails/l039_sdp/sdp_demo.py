"""Sensitive Data Protection, live: find personal data in a
support note, then hide it three ways.

    python sdp_demo.py find
    python sdp_demo.py hide
    python sdp_demo.py fixed     # with an exclusion rule
"""
import sys
import textwrap

from backoffice import sdp

NOTE = (
    "Customer Kiran Rao (kiran.rao@example.com, phone "
    "+91 98765 43210) says order D-5005 arrived broken. "
    "Refund to card 4111 1111 1111 1111. PAN on the invoice: "
    "ABCPR1234K. Ship the replacement to 14 Lake Road, Pune.")


def wrap(label, text):
    print(textwrap.fill(f"{label:<8}{text}", 96,
                        subsequent_indent=" " * 8) + "\n")


def find():
    wrap("note", NOTE)
    print(f"{'found':<24}{'likelihood':<15}text")
    for f in sdp.inspect(NOTE):
        print(f"{f.info_type.name:<24}"
              f"{f.likelihood.name:<15}{f.quote}")


def hide(rules=False):
    wrap("note", NOTE)
    for method in ("mask", "label", "token"):
        wrap(method, sdp.deidentify(NOTE, method, rules))
    token = sdp.deidentify(NOTE, "token", rules)
    wrap("back", sdp.reidentify(token))


if __name__ == "__main__":
    {"find": find, "hide": hide,
     "fixed": lambda: hide(rules=True)}[sys.argv[1]]()
