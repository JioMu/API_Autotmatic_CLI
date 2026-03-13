"""接口签名工具：生成可复验的签名串与辅助参数。"""
import hmac
import hashlib
import time
import uuid


# 根据参数生成稳定的签名字符串，避免顺序导致签名不一致。
def build_sign(params, secret, algo="HMAC-SHA256"):
    items = sorted((k, str(v)) for k, v in params.items())
    sign_str = "&".join([f"{k}={v}" for k, v in items])

    if algo.upper() == "HMAC-SHA256":
        return hmac.new(secret.encode(), sign_str.encode(), hashlib.sha256).hexdigest()
    if algo.upper() == "MD5":
        return hashlib.md5((sign_str + secret).encode()).hexdigest()

    raise ValueError(f"不支持的签名算法: {algo}")


# 确保时间戳存在，防止重放攻击。
def ensure_timestamp(params, key="timestamp"):
    if key not in params:
        params[key] = int(time.time())
    return params


# 确保随机串存在，增强唯一性。
def ensure_nonce(params, key="nonce"):
    if key not in params:
        params[key] = uuid.uuid4().hex
    return params
