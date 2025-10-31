import toml
from pathlib import Path

CONFIG_DIR = Path.home() / ".ftcli"
CONFIG_FILE = CONFIG_DIR / "config.toml"

def get_config() -> dict:
    if not CONFIG_FILE.exists():
        return {}
    with open(CONFIG_FILE, 'r') as f:
        return toml.load(f)

def set_config_value(key: str, value):
    CONFIG_DIR.mkdir(exist_ok=True)
    config = get_config()
    config[key] = value
    with open(CONFIG_FILE, 'w') as f:
        toml.dump(config, f)
    print(f"Configuration mise à jour : '{key}' = '{value}'")
