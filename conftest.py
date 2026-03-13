import sys
from pathlib import Path

# 将项目根目录加入 sys.path，方便直接导入本地模块。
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


# 允许通过 --env 切换环境。
def pytest_addoption(parser):
    parser.addoption(
        "--env",
        action="store",
        default=None,
        help="环境名称: dev/test/prod",
    )


# 读取配置并注入到测试会话。
@pytest.fixture(scope="session")
def config(request):
    env_name = request.config.getoption("--env")
    return load_config(env_name)


# 运行期上下文：保存动态变量与最近响应。
@pytest.fixture(scope="session")
def runtime_context(config):
    return Context(config)


# 注册 hook：动态参数、加密、签名、变量提取。
@pytest.fixture(scope="session")
def hook_manager():
    manager = HookManager()
    manager.add_before_request(hook_resolve_dynamic)
    manager.add_before_request(hook_apply_encrypt)
    manager.add_before_request(hook_apply_sign)
    manager.add_after_response(hook_extract_vars)
    return manager


# Token 管理器：用于自动刷新与请求注入。
@pytest.fixture(scope="session")
def token_manager():
    return TokenManager()


# HTTP 客户端：所有接口请求入口。
@pytest.fixture(scope="session")
def http_client(config, token_manager, hook_manager, runtime_context):
    return HttpClient(
        base_url=config.get("base_url"),
        timeout=config.get("timeout", 10),
        token_manager=token_manager,
        hook_manager=hook_manager,
        runtime=runtime_context,
    )


# 认证服务：负责登录与 token 刷新。
@pytest.fixture(scope="session")
def auth_service(http_client, token_manager, config):
    auth_api = AuthAPI(http_client)
    service = AuthService(auth_api, token_manager, config)
    token_manager.set_refresh_callable(service.login)
    return service


# 会话启动时初始化 token，避免首次请求无 token。
@pytest.fixture(scope="session", autouse=True)
def _init_auth(auth_service):
    return None


# 用户服务：提供用户查询能力。
@pytest.fixture(scope="session")
def user_service(http_client):
    user_api = UserAPI(http_client)
    return UserService(user_api)
