import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pytest

from utils.config_loader import load_config
from common.context import Context
from common.token_manager import TokenManager
from common.http_client import HttpClient
from common.hooks import (
    HookManager,
    hook_resolve_dynamic,
    hook_apply_encrypt,
    hook_apply_sign,
    hook_extract_vars,
)
from api.auth_api import AuthAPI
from api.user_api import UserAPI
from service.auth_service import AuthService
from service.user_service import UserService


def pytest_addoption(parser):
    parser.addoption(
        "--env",
        action="store",
        default=None,
        help="Environment name: dev/test/prod",
    )


@pytest.fixture(scope="session")
def config(request):
    env_name = request.config.getoption("--env")
    return load_config(env_name)


@pytest.fixture(scope="session")
def runtime_context(config):
    return Context(config)


@pytest.fixture(scope="session")
def hook_manager():
    manager = HookManager()
    manager.add_before_request(hook_resolve_dynamic)
    manager.add_before_request(hook_apply_encrypt)
    manager.add_before_request(hook_apply_sign)
    manager.add_after_response(hook_extract_vars)
    return manager


@pytest.fixture(scope="session")
def token_manager():
    return TokenManager()


@pytest.fixture(scope="session")
def http_client(config, token_manager, hook_manager, runtime_context):
    return HttpClient(
        base_url=config.get("base_url"),
        timeout=config.get("timeout", 10),
        token_manager=token_manager,
        hook_manager=hook_manager,
        runtime=runtime_context,
    )


@pytest.fixture(scope="session")
def auth_service(http_client, token_manager, config):
    auth_api = AuthAPI(http_client)
    service = AuthService(auth_api, token_manager, config)
    token_manager.set_refresh_callable(service.login)
    return service


@pytest.fixture(scope="session", autouse=True)
def _init_auth(auth_service):
    return None


@pytest.fixture(scope="session")
def user_service(http_client):
    user_api = UserAPI(http_client)
    return UserService(user_api)
