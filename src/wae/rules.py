from __future__ import annotations

import json
from pathlib import Path

from wae.config import settings
from wae.schemas import Rule


def load_rules(path: str | None = None) -> list[Rule]:
    rules_path = Path(path or settings.rules_path)
    data = json.loads(rules_path.read_text(encoding="utf-8"))
    return [Rule.model_validate(item) for item in data]
