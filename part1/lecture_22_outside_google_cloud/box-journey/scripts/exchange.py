"""An imitation of the exchange office of Google, for our laptop. It gives out a badge that opens nothing.
A letter from the company comes in, a badge for a short time goes out. The real one: sts.googleapis.com"""

import jwt
import uvicorn
from fastapi import FastAPI, Form, HTTPException

app = FastAPI()
TRUSTED = "http://localhost:9000"  # the provider: which login do we believe?
ONLY = "desk-basement"  # the condition: which program may come in?
keys = jwt.PyJWKClient(f"{TRUSTED}/keys")


@app.post("/v1/token")
def token(subject_token: str = Form(), audience: str = Form()):
    try:
        key = keys.get_signing_key_from_jwt(subject_token).key
        words = jwt.decode(subject_token, key, algorithms=["RS256"], issuer=TRUSTED, audience="google-cloud")
        assert words["sub"] == ONLY, f"{words['sub']} is not in the condition"
    except Exception as e:
        print("no badge:", str(e)[:70], flush=True)
        raise HTTPException(400, {"error": "invalid_grant", "error_description": str(e)[:70]})
    print("a badge for:", words["sub"], flush=True)
    return {
        "access_token": "practice-badge-that-opens-nothing",
        "issued_token_type": "urn:ietf:params:oauth:token-type:access_token",
        "token_type": "Bearer",
        "expires_in": 3600,
    }


if __name__ == "__main__":
    uvicorn.run(app, port=9001, log_level="warning")
