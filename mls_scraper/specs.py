from pathlib import Path
from typing import Any, Dict

TEAM_SPECS_DIR = Path(__file__).resolve().parent / "team_specs"


def load_team_spec(spec_name: str) -> Dict[str, Any]:
    if not spec_name:
        raise ValueError("A team spec name is required.")

    spec_path = TEAM_SPECS_DIR / f"{spec_name}.yml"
    if not spec_path.exists():
        raise FileNotFoundError(f"Team spec not found: {spec_path}")

    import yaml

    with spec_path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}

    if not isinstance(data, dict):
        raise ValueError(f"Team spec must be a mapping: {spec_path}")

    if not data.get("team_name"):
        raise ValueError(f"Missing team_name in spec: {spec_path}")

    pages = data.get("pages")
    if not isinstance(pages, list) or not pages:
        raise ValueError(f"Spec must define at least one page: {spec_path}")

    return data
