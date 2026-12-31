"""A tiny company login for our tests. In real life: Entra ID, Okta, Keycloak or something like it.
/keys      the public keys, everybody may read them
/letter    a signed letter: for whom is it, and how long is it valid?"""

import json
import time

import jwt
import uvicorn
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi import FastAPI

ME = "http://localhost:9000"
secret = rsa.generate_private_key(public_exponent=65537, key_size=2048)  # new at each start, and never on the disk
app = FastAPI()


@app.get("/keys")
def keys():
    key = json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(secret.public_key()))
    return {"keys": [key | {"kid": "k1", "alg": "RS256", "use": "sig"}]}


@app.get("/letter")
def letter(name: str = "omar", audience: str = "company-desk", seconds: int = 3600):
    now = int(time.time())
    words = {"iss": ME, "sub": name, "email": f"{name}@bluebasket.example", "aud": audience}
    return jwt.encode(words | {"iat": now, "exp": now + seconds}, secret, "RS256", headers={"kid": "k1"})


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=9000, log_level="warning")
