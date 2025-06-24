# config.py
import yaml
from pathlib import Path

CONFIG_PATH = Path(__file__).parent / "config.yaml"

with open(CONFIG_PATH, "r") as f:
    CONFIG = yaml.safe_load(f)

def get_config(section: str, key: str = None, default=None):
    if key:
        return CONFIG.get(section, {}).get(key, default)
    return CONFIG.get(section, default)
