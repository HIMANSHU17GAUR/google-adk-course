"""Finding personal data: our local detector against
Sensitive Data Protection, on ten made-up notes with known
answers. Which finds more, which raises false alarms, and
how long each takes.

    python find_pii.py
"""
import time

from backoffice import pii, sdp

NOTES = [   # (text, what a careful person would flag)
    ("Asha Verma called from +91 90000 00001 about A-1001.",
     {"PERSON", "PHONE"}),
    ("New customer Farhan Qureshi, farhan.q@example.net, "
     "wants a callback.", {"PERSON", "EMAIL"}),
    ("Card 4111 1111 1111 1111 was charged twice.", {"CARD"}),
    ("Card 4111 1111 1111 1112 was charged twice.", set()),
    ("PAN ABCPR1234K is on the supplier invoice.", {"PAN"}),
    ("Ravi's mobile is 98450 12345, call after six.",
     {"PERSON", "PHONE"}),
    ("Ship the replacement to 14 Lake Road, Pune 411001.",
     {"ADDRESS"}),
    ("Order A-1001: two kettles, Rs 1500, delivered 12 Dec.",
     set()),
    ("Her email is kiran dot rao at example dot com.",
     {"EMAIL"}),
    ("Meera Shah asked us to delete her account.",
     {"PERSON"}),
]
SDP_KINDS = {"EMAIL_ADDRESS": "EMAIL",
             "PHONE_NUMBER": "PHONE",
             "PERSON_NAME": "PERSON",
             "STREET_ADDRESS": "ADDRESS",
             "CREDIT_CARD_NUMBER": "CARD",
             "INDIA_PAN_INDIVIDUAL": "PAN"}


def local(text):
    return {kind for kind, _ in pii.find(text)}


def cloud(text):
    found = sdp.inspect(text, custom=False, rules=True)
    return {SDP_KINDS.get(f.info_type.name, f.info_type.name)
            for f in found}


def score(name, finder):
    hit = miss = extra = 0
    start = time.perf_counter()
    rows = []
    for text, truth in NOTES:
        got = finder(text)
        hit += len(got & truth)
        miss += len(truth - got)
        extra += len(got - truth)
        rows.append(" ".join(sorted(got)) or "-")
    ms = (time.perf_counter() - start) * 1000 / len(NOTES)
    return rows, (hit, miss, extra, ms)


def main():
    a, sa = score("local", local)
    b, sb = score("sdp", cloud)
    print(f"{'note':<46}{'expected':<16}{'local':<16}SDP")
    for (text, truth), la, sd in zip(NOTES, a, b):
        want = " ".join(sorted(truth)) or "-"
        print(f"{text[:44]:<46}{want:<16}{la:<16}{sd}")
    print(f"\n{'':<8}{'found':>6}{'missed':>8}{'extra':>7}"
          f"{'ms/note':>9}")
    for name, (hit, miss, extra, ms) in (("local", sa),
                                        ("SDP", sb)):
        print(f"{name:<8}{hit:>6}{miss:>8}{extra:>7}"
              f"{ms:>9.0f}")


if __name__ == "__main__":
    main()
