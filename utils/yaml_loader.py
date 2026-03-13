import yaml
from pathlib import Path


def load_yaml(path):
    yaml_path = Path(path)
    if not yaml_path.exists():
        raise FileNotFoundError(f"YAML file not found: {yaml_path}")
    with yaml_path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return data or {}


def load_test_data(path, key="cases"):
    data = load_yaml(path)
    cases = data.get(key, [])
    if not isinstance(cases, list):
        raise ValueError(f"YAML key '{key}' must be a list in {path}")
    return cases
