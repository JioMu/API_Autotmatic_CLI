import hmac
import hashlib
import time
import uuid


# Build a deterministic sign string from sorted params.
def build_sign(params, secret, algo="HMAC-SHA256"):
    items = sorted((k, str(v)) for k, v in params.items())
    sign_str = "&".join([f"{k}={v}" for k, v in items])

    if algo.upper() == "HMAC-SHA256":
        return hmac.new(secret.encode(), sign_str.encode(), hashlib.sha256).hexdigest()
    if algo.upper() == "MD5":
        return hashlib.md5((sign_str + secret).encode()).hexdigest()

    raise ValueError(f"Unsupported sign algo: {algo}")


# Ensure timestamp exists in params for anti-replay.
def ensure_timestamp(params, key="timestamp"):
    if key not in params:
        params[key] = int(time.time())
    return params


# Ensure nonce exists in params for uniqueness.
def ensure_nonce(params, key="nonce"):
    if key not in params:
        params[key] = uuid.uuid4().hex
    return params
