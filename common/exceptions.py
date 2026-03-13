class FrameworkError(Exception):
    pass


class ConfigError(FrameworkError):
    pass


class APIError(FrameworkError):
    pass


class AuthError(FrameworkError):
    pass
