"""A real letter, and a clock that is wrong: python -m scripts.clock"""

import time

import jwt
from cryptography.hazmat.primitives.asymmetric import rsa

key = rsa.generate_private_key(public_exponent=65537, key_size=2048)


def read(minutes, leeway):
    """The company writes a letter for five minutes. Its clock and our clock are some minutes apart."""
    now = time.time() - minutes * 60  # the time on the clock of the company
    letter = jwt.encode({"iat": now, "nbf": now, "exp": now + 300}, key, "RS256")
    try:
        jwt.decode(letter, key.public_key(), algorithms=["RS256"], leeway=leeway)
        return "okay"
    except jwt.InvalidTokenError as e:
        return type(e).__name__


print(f"{'our clock':22}{'strict':26}60 seconds of patience")
for minutes, words in (
    (0, "is right"),
    (-0.5, "is 30 seconds slow"),
    (-10, "is 10 minutes slow"),
    (10, "is 10 minutes fast"),
):
    print(f"{words:22}{read(minutes, 0):26}{read(minutes, 60)}")
