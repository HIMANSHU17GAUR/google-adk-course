"""A tamper-evident audit trail. Each record carries an HMAC
over its own body and the previous record's MAC, so editing,
deleting or reordering a line breaks the chain. An anchor,
the last MAC kept somewhere else, catches lines cut off the
end, and a rewrite by someone who stole the key."""
import hashlib
import hmac
import json
from pathlib import Path


def mac(key, prev, body):
    data = (prev + body).encode()
    digest = hmac.new(key, data, hashlib.sha256)
    return digest.hexdigest()[:32]


class Chain:
    def __init__(self, path, key):
        self.path, self.key = Path(path), key
        self.seq, self.prev = 0, "start"

    def append(self, record):
        self.seq += 1
        body = json.dumps({"seq": self.seq, **record},
                          sort_keys=True)
        self.prev = mac(self.key, self.prev, body)
        with self.path.open("a") as f:
            f.write(json.dumps({"body": body,
                                "mac": self.prev}) + "\n")

    def anchor(self):
        """Store this outside the log: another bucket, another
        project, another team."""
        return {"seq": self.seq, "mac": self.prev}


def verify(path, key, anchor=None):
    """A list of problems; empty means the chain holds."""
    problems, prev, expect = [], "start", 1
    lines = Path(path).read_text().splitlines()
    for n, line in enumerate(lines, 1):
        row = json.loads(line)
        seq = json.loads(row["body"])["seq"]
        if seq != expect:
            problems.append(f"line {n}: expected record "
                            f"{expect}, found {seq}")
        if mac(key, prev, row["body"]) != row["mac"]:
            problems.append(f"line {n}: MAC does not match")
        prev, expect = row["mac"], seq + 1
    if anchor and anchor["mac"] != prev:
        problems.append(f"end: anchor is record "
                        f"{anchor['seq']}, log ends at "
                        f"record {expect - 1}")
    return problems
