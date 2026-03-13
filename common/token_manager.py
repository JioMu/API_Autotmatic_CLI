import time
from common.exceptions import AuthError


class TokenManager:
    def __init__(self):
        self._token = None
        self._expire_at = 0
        self._refresh_callable = None

    def set_refresh_callable(self, func):
        self._refresh_callable = func

    def set_token(self, token, expires_in):
        self._token = token
        self._expire_at = int(time.time()) + int(expires_in)

    def is_expired(self):
        return not self._token or time.time() >= self._expire_at

    def get_token(self):
        if self.is_expired():
            self.refresh()
        return self._token

    def refresh(self):
        if not self._refresh_callable:
            raise AuthError("Token expired and no refresh callable is configured")
        token_info = self._refresh_callable()
        token = token_info.get("token")
        expires_in = token_info.get("expires_in", 300)
        if not token:
            raise AuthError("Refresh did not return a token")
        self.set_token(token, expires_in)
