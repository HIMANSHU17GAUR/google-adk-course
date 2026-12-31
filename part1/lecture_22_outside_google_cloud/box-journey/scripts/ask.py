"""One question to the server: python -m scripts.ask http://localhost:8080 chat-1 "Where is order A-1001?" """

import sys

import httpx

url, chat, text = sys.argv[1:4]
person = sys.argv[4] if len(sys.argv) > 4 else "omar"
r = httpx.post(
    f"{url}/ask",
    json={"text": text, "chat": chat},
    headers={"x-test-user": f"{person}@bluebasket.example"},
    timeout=60,
)
print(r.status_code, r.json().get("answer") or r.json())
if r.status_code == 200:
    print(f"(copy {r.json()['copy']}, {'a new chat' if r.json()['new_chat'] else 'I know this chat'})")
