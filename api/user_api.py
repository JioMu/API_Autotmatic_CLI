"""用户接口层：封装查询类接口。"""
class UserAPI:
    def __init__(self, http_client):
        self.http_client = http_client

    def get_user(self, user_id, meta=None):
        params = {"user_id": user_id}
        return self.http_client.get("/get", params=params, meta=meta)
