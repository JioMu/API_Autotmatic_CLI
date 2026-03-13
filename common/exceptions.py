"""自定义异常定义：用于统一异常类型。"""
class FrameworkError(Exception):
    pass


class ConfigError(FrameworkError):
    pass


class APIError(FrameworkError):
    pass


class AuthError(FrameworkError):
    pass
