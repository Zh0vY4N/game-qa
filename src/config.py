import yaml
from pathlib import Path

CONFIG_PATH = Path(__file__).parent.parent / "config.yaml"


def load_config() -> dict:
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def save_config(config: dict):
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        yaml.dump(config, f, allow_unicode=True, default_flow_style=False)


def get_project_root() -> Path:
    return Path(__file__).parent.parent


def get_data_dir() -> Path:
    d = get_project_root() / "data"
    d.mkdir(exist_ok=True)
    return d


def get_db_dir() -> Path:
    d = get_project_root() / "db"
    d.mkdir(exist_ok=True)
    return d
