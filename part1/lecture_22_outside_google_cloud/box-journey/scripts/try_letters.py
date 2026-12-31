"""Six visitors come to our door. Only two may come in."""

import httpx

DESK, LOGIN = "http://localhost:8080", "http://localhost:9000"


def letter(**what):
    return httpx.get(f"{LOGIN}/letter", params=what).json()


good = letter(name="grace")
head, words, sign = good.split(".")
other = letter(name="omar").split(".")[1]
VISITORS = {
    "Grace, with a good letter": good,
    "Omar, with a good letter": letter(name="omar"),
    "Omar, with an old letter": letter(name="omar", seconds=-120),
    "Omar, with a letter for the canteen": letter(name="omar", audience="canteen"),
    "Omar, on Grace's letter": f"{head}.{other}.{sign}",
    "somebody without a letter": "",
}
for name, paper in VISITORS.items():
    r = httpx.post(
        f"{DESK}/ask",
        json={"text": "Is invoice R-78 correct?", "chat": "letter-1"},
        headers={"authorization": f"Bearer {paper}"} if paper else {},
        timeout=60,
    )
    print(f"{name:<37}{r.status_code}  {r.json().get('answer', r.json().get('detail')).strip()[:90]}")
