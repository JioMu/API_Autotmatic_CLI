import time
import uuid
from common.logger import get_logger


# Auth service handles login and token lifecycle.
class AuthService:
    def __init__(self, auth_api, token_manager, config):
        self.auth_api = auth_api
        self.token_manager = token_manager
        self.config = config
        self.logger = get_logger(self.__class__.__name__)

    def login(self, username=None, password=None, meta=None, runtime_context=None):
        auth_conf = self.config.get("auth", {})
        username = username or auth_conf.get("username")
        password = password or auth_conf.get("password")
        expires_in = int(auth_conf.get("token_expire_seconds", 300))

        response = self.auth_api.login(username, password, meta=meta)
        data = response.json()

        token_seed = f"{username}-{int(time.time())}-{uuid.uuid4().hex}"
        token = token_seed

        self.token_manager.set_token(token, expires_in)
        if runtime_context is not None:
            runtime_context.set("token", token)

        self.logger.info("Login successful, token issued")

        return {
            "token": token,
            "expires_in": expires_in,
            "raw": data,
            "response": response,
        }
