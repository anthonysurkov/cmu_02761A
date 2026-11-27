import yaml
from pathlib import Path

with open("config.yaml") as f:
    cfg = yaml.safe_load(f)

IMG_DIR = Path(cfg["paths"]["img_dir"])
