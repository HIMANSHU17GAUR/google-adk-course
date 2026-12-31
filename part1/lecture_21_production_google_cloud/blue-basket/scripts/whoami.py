"""Who is this program, a person or a machine? python -m scripts.whoami"""

import google.auth
from google.auth import exceptions

try:
    key, _ = google.auth.default()
except exceptions.DefaultCredentialsError:
    print("I am nobody. There is no login here.")
else:
    kind = f"{type(key).__module__}.{type(key).__name__}"
    if "compute_engine" in kind:
        who = "a machine, with a login from Google Cloud and without a key file"
    elif "impersonated" in kind:
        who = "a person who borrows the rights of a machine"
    elif "service_account" in kind:
        who = "a machine with a KEY FILE. Please get rid of this file"
    elif "external_account" in kind or "identity_pool" in kind:
        who = "a machine from outside, with a borrowed login and without a key file"
    else:
        who = "a person. On a server, this is a mistake"
    print(f"I am {who}.\n({kind})")
