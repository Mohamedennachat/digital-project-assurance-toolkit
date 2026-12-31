from pathlib import Path

import pandas as pd
import yaml

DATA_DIR = Path("data/sample")
RULES_PATH = Path("config/rules.yaml")


def load_csv(name: str, data_dir: Path = DATA_DIR) -> pd.DataFrame:
    """Load a sample CSV. Every cell stays text, and empty cells stay empty."""
    return pd.read_csv(data_dir / name, dtype=str, keep_default_na=False)


def load_rules(path: Path = RULES_PATH) -> dict:
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)