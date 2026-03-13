"""运行期上下文：跨用例共享变量、保存最近响应。"""
class Context:
    def __init__(self, config):
        self.config = config
        self.vars = {}
        self.last_response = None

    def set(self, key, value):
        self.vars[key] = value

    def get(self, key, default=None):
        return self.vars.get(key, default)

    def set_last_response(self, response):
        self.last_response = response
