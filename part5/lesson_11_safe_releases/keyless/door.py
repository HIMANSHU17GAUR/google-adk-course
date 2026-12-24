"""A door without a key: who may come in, and with which note?

python door.py       a toy on the laptop, not Google, not GitHub
"""

import time

from cryptography.hazmat.primitives import serialization as form
from cryptography.hazmat.primitives.asymmetric import rsa
from google.auth import crypt, jwt

DOOR = "the-door-of-staydesk"  # for whom the note is written


def new_pen():
    """A pen that signs, and the page which proves its hand."""
    key = rsa.generate_private_key(65537, 2048)
    secret = key.private_bytes(
        form.Encoding.PEM,
        form.PrivateFormat.TraditionalOpenSSL,
        form.NoEncryption(),
    )
    public = key.public_key().public_bytes(
        form.Encoding.PEM, form.PublicFormat.SubjectPublicKeyInfo
    )
    return crypt.RSASigner.from_string(secret), public


GITHUB, GITHUB_PAGE = new_pen()  # everybody may read the page
THIEF, _ = new_pen()


def note(pen, repo, branch="main", minutes_ago=0):
    """What GitHub writes for one job. It lives for 5 minutes."""
    born = int(time.time()) - 60 * minutes_ago
    facts = {
        "aud": DOOR,
        "repository": repo,
        "ref": f"refs/heads/{branch}",
        "iat": born,
        "exp": born + 300,
    }
    return jwt.encode(pen, facts)


def ours(facts):
    """The condition. Without it, all of GitHub may come in."""
    return (
        facts["repository"] == "seaview/staydesk"
        and facts["ref"] == "refs/heads/main"
    )


def door(paper, condition=None):
    try:
        facts = jwt.decode(paper, GITHUB_PAGE, audience=DOOR)
    except ValueError as error:
        return "NO   " + str(error).split(",")[0].split(":")[0]
    if condition and not condition(facts):
        return "NO   not our repository, or not main"
    return "yes  come in for one hour"


def main():
    us, other = "seaview/staydesk", "stranger/tools"
    good, strange = note(GITHUB, us), note(GITHUB, other)
    print("our job, main          ", door(good, ours))
    print("a stranger, no rule    ", door(strange))
    print("a stranger, with rule  ", door(strange, ours))
    print("our job, branch test   ",
          door(note(GITHUB, us, "test"), ours))
    print("a note of the thief    ", door(note(THIEF, us), ours))
    print("our note, 10 min old   ",
          door(note(GITHUB, us, minutes_ago=10), ours))


if __name__ == "__main__":
    main()
