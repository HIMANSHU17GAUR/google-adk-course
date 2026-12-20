"""Read secrets from Secret Manager at run time, with a
short cache: no secret in code, in .env, or in the prompt."""
import time

from google.cloud import secretmanager

_client = None
_cache = {}                 # name -> (value, time read)


def client():
    global _client
    _client = _client or \
        secretmanager.SecretManagerServiceClient()
    return _client


def get_secret(name, version="latest", ttl=300):
    """name: projects/P/secrets/ID. Cached for ttl seconds,
    so a rotation is picked up within five minutes."""
    path = f"{name}/versions/{version}"
    value, at = _cache.get(path, (None, 0))
    if value is None or time.time() - at > ttl:
        r = client().access_secret_version(name=path)
        value = r.payload.data.decode()
        _cache[path] = (value, time.time())
    return value
