from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class RouteRepository:
    def __init__(self, data_file: Path | None = None) -> None:
        base_dir = Path(__file__).resolve().parent.parent
        self.data_file = data_file or base_dir / "data" / "routes.json"

    def get_line(self) -> dict[str, Any]:
        with self.data_file.open(encoding="utf-8") as file:
            payload = json.load(file)
        return payload["line"]
