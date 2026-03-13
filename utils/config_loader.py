"""配置加载器：支持环境切换与安全配置合并。"""
import os
from pathlib import Path
from utils.yaml_loader import load_yaml
from common.exceptions import ConfigError


def _project_root():
    return Path(__file__).resolve().parents[1]


# 读取 config.yaml，并根据 --env/ENV 选择环境。
def load_config(env_override=None):
    config_path = _project_root() / "config" / "config.yaml"
    config = load_yaml(config_path)

    project = config.get("project", {})
    default_env = project.get("env", "dev")
    env_name = env_override or os.getenv("ENV") or default_env

    envs = config.get("environments", {})
    if env_name not in envs:
        raise ConfigError(f"未知环境: {env_name}. 可选: {list(envs.keys())}")

    env_config = dict(envs[env_name])
    env_config["env_name"] = env_name
    env_config["project"] = project
    env_config["security"] = config.get("security", {})
    return env_config
