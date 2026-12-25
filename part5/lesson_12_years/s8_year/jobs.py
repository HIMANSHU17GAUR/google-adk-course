"""The jobs of one year. This is our plan for StayDesk, an
example: minutes and owners are what we want, not measured.

each line: job, months, minutes, owner, proof that it is done
"""

ALL = range(1, 13)
QUARTER = 1, 4, 7, 10

JOBS = [
    ("libraries", ALL, 60, "you", "gate is green, new lock file"),
    ("20 chats", ALL, 45, "Meera", "a list of wrong answers"),
    ("cost", ALL, 15, "you", "cents for one booking"),
    ("keys", QUARTER, 45, "you", "nobody uses the old key"),
    ("access", QUARTER, 30, "manager", "who left, is gone"),
    ("restore", (2, 8), 90, "you", "RPO and RTO, with the date"),
    ("chaos", (3, 9), 90, "you", "good, honest, bad: counted"),
    ("switch-off", (3, 9), 20, "Meera", "off and on again"),
    ("documents", (5, 11), 120, "Meera", "each page has a date"),
    ("old chats", (6, 12), 30, "you", "the delete job works"),
    ("NEW MODEL", (2, 3, 4), 180, "you", "gate: new against old"),
    ("load test", (11,), 120, "you", "p95 with 100 guests"),
    ("no releases", (12,), 0, "all", "20 December to 5 January"),
]
# docs.cloud.google.com/gemini/platform/models/model-versions,
# read on 24 December 2026: "or later" can become a later day.
DATES = {5: "19 May: gemini-3.5-flash may retire from today"}
