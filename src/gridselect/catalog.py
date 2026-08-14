from __future__ import annotations

import os
from pathlib import Path

import yaml

from .models import Product


DEFAULT_CATALOG = Path("data/product_catalog.yaml")


def catalog_path() -> Path:
    return Path(os.getenv("GRIDSELECT_CATALOG", str(DEFAULT_CATALOG)))


def load_catalog(path: str | Path | None = None) -> list[Product]:
    raw = yaml.safe_load(Path(path or catalog_path()).read_text(encoding="utf-8"))
    return [Product(**item) for item in raw["products"]]


def catalog_disclaimer(path: str | Path | None = None) -> str:
    raw = yaml.safe_load(Path(path or catalog_path()).read_text(encoding="utf-8"))
    return str(raw["disclaimer"])
