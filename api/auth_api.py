"""认证接口层：仅负责请求参数组装与调用。"""
class AuthAPI:
    def __init__(self, http_client):
        self.http_client = http_client

    def login(self, username, password, meta=None):
        payload = {"username": username, "password": password}
        return self.http_client.post("/post", json=payload, add_auth=False, meta=meta)
