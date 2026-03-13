from common.logger import get_logger


# User service handles query APIs and data shaping.
class UserService:
    def __init__(self, user_api):
        self.user_api = user_api
        self.logger = get_logger(self.__class__.__name__)

    def query_user(self, user_id, meta=None):
        response = self.user_api.get_user(user_id, meta=meta)
        data = response.json()
        self.logger.info(f"User query success: user_id={user_id}")
        return {
            "user_id": user_id,
            "raw": data,
            "response": response,
        }
