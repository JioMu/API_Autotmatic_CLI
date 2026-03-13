"""YAML 读取工具：提供配置与用例数据加载能力。"""
import yaml
from pathlib import Path


def load_yaml(path):
    yaml_path = Path(path)
    if not yaml_path.exists():
        raise FileNotFoundError(f"YAML 文件不存在: {yaml_path}")
    with yaml_path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return data or {}


# 默认从 cases 节点读取列表类型用例。
def load_test_data(path, key="cases"):
    data = load_yaml(path)
    cases = data.get(key, [])
    if not isinstance(cases, list):
        raise ValueError(f"YAML 键 '{key}' 必须是列表: {path}")
    return cases
