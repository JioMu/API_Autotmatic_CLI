from dataclasses import dataclass
from typing import Any, Dict, Optional

from jsonpath_ng import parse

from common.crypto import aes_encrypt, rsa_encrypt
from common.signer import build_sign, ensure_nonce, ensure_timestamp
from utils.param_resolver import resolve_data


# Request context passed through hooks to allow mutation.
@dataclass
class RequestContext:
    method: str
    url: str
    path: str
    params: Dict[str, Any]
    json: Optional[Dict[str, Any]]
    headers: Dict[str, Any]
    add_auth: bool
    meta: Dict[str, Any]
    runtime: Any


# Hook manager for request/response and case lifecycle.
class HookManager:
    def __init__(self):
        self.before_request = []
        self.after_response = []
        self.before_case = []
        self.after_case = []

    def add_before_request(self, func):
        self.before_request.append(func)

    def add_after_response(self, func):
        self.after_response.append(func)

    def add_before_case(self, func):
        self.before_case.append(func)

    def add_after_case(self, func):
        self.after_case.append(func)

    def run_before_request(self, ctx: RequestContext):
        for func in self.before_request:
            func(ctx)

    def run_after_response(self, ctx: RequestContext, response):
        for func in self.after_response:
            func(ctx, response)

    def run_before_case(self, case, runtime):
        for func in self.before_case:
            func(case, runtime)

    def run_after_case(self, case, runtime, response=None):
        for func in self.after_case:
            func(case, runtime, response)


# Built-in hooks below

def hook_resolve_dynamic(ctx: RequestContext):
    # Replace ${} placeholders in params/json/headers.
    if ctx.runtime is None:
        return

    ctx.params = resolve_data(ctx.params or {}, ctx.runtime)
    if isinstance(ctx.json, dict):
        ctx.json = resolve_data(ctx.json, ctx.runtime)
    ctx.headers = resolve_data(ctx.headers or {}, ctx.runtime)


def _merge_config(meta_block, config_block):
    merged = dict(config_block or {})
    merged.update(meta_block or {})
    return merged


def hook_apply_encrypt(ctx: RequestContext):
    # Encrypt specified fields using AES/RSA.
    if ctx.runtime is None:
        return

    cfg = ctx.runtime.config.get("security", {})
    encrypt_cfg = _merge_config(ctx.meta.get("encrypt"), cfg.get("crypto"))
    if not encrypt_cfg.get("enabled"):
        return

    algorithm = (encrypt_cfg.get("algorithm") or "AES").upper()
    fields = encrypt_cfg.get("fields", [])
    key = encrypt_cfg.get("key", "")
    iv = encrypt_cfg.get("iv", "")
    public_key = encrypt_cfg.get("public_key", "")

    def encrypt_value(value):
        if value is None:
            return value
        value_str = str(value)
        if algorithm == "AES":
            return aes_encrypt(value_str, key, iv)
        if algorithm == "RSA":
            return rsa_encrypt(value_str, public_key)
        return value

    def apply_fields(data):
        if not isinstance(data, dict):
            return data
        for field in fields:
            if field in data:
                data[field] = encrypt_value(data[field])
        return data

    ctx.params = apply_fields(ctx.params or {})
    if isinstance(ctx.json, dict):
        ctx.json = apply_fields(ctx.json)


def hook_apply_sign(ctx: RequestContext):
    # Add timestamp/nonce and sign parameters.
    if ctx.runtime is None:
        return

    cfg = ctx.runtime.config.get("security", {})
    sign_cfg = _merge_config(ctx.meta.get("sign"), cfg.get("sign"))
    if not sign_cfg.get("enabled"):
        return

    algo = sign_cfg.get("algorithm", "HMAC-SHA256")
    secret = sign_cfg.get("secret", "")
    sign_key = sign_cfg.get("key", "sign")
    add_to = sign_cfg.get("add_to", "header")
    ts_key = sign_cfg.get("timestamp_key", "timestamp")
    nonce_key = sign_cfg.get("nonce_key", "nonce")

    sign_params = {}
    if isinstance(ctx.params, dict):
        sign_params.update(ctx.params)
    if isinstance(ctx.json, dict):
        sign_params.update(ctx.json)

    ensure_timestamp(sign_params, ts_key)
    ensure_nonce(sign_params, nonce_key)

    sign_value = build_sign(sign_params, secret, algo=algo)

    if add_to == "header":
        ctx.headers[sign_key] = sign_value
        ctx.headers[ts_key] = sign_params[ts_key]
        ctx.headers[nonce_key] = sign_params[nonce_key]
    elif add_to == "query":
        ctx.params[sign_key] = sign_value
        ctx.params[ts_key] = sign_params[ts_key]
        ctx.params[nonce_key] = sign_params[nonce_key]
    else:
        if ctx.json is None:
            ctx.json = {}
        ctx.json[sign_key] = sign_value
        ctx.json[ts_key] = sign_params[ts_key]
        ctx.json[nonce_key] = sign_params[nonce_key]


def hook_extract_vars(ctx: RequestContext, response):
    # Extract variables into runtime context using JSONPath.
    if ctx.runtime is None:
        return

    ctx.runtime.set_last_response(response)
    extract_map = ctx.meta.get("extract") if ctx.meta else None
    if not extract_map:
        return

    try:
        resp_json = response.json()
    except ValueError:
        return

    for key, expr in extract_map.items():
        value = parse(expr).find(resp_json)
        actual = value[0].value if value else None
        ctx.runtime.set(key, actual)
