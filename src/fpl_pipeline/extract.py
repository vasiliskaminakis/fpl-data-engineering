
import json
import logging
from datetime import datetime, timezone
from pathlib import Path

import requests

BASE_URL = "https://fantasy.premierleague.com/api/"

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


def fetch_api_data(endpoint: str):
    """Retrieve JSON data from an FPL API endpoint."""
    url = f"{BASE_URL}{endpoint}"

    logger.info("Requesting data from %s", url)

    response = requests.get(
        url,
        headers={"User-Agent": "fpl-data-engineering/1.0"},
        timeout=30
    )

    response.raise_for_status()

    data = response.json()

    logger.info("Successfully retrieved data from %s", endpoint)

    return data


def save_raw_data(data, endpoint: str, run_id: str):
    """Save an API response as a timestamped JSON file."""
    output_dir = RAW_DATA_DIR / endpoint
    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = output_dir / f"{run_id}.json"

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)

    logger.info("Raw data saved to %s", output_path)

    return output_path


def extract_bootstrap_static(run_id: str):
    """Extract players, teams, gameweeks and positions."""
    data = fetch_api_data("bootstrap-static/")

    required_keys = ["elements", "teams", "events", "element_types"]

    for key in required_keys:
        if key not in data:
            raise ValueError(f"Missing required field: {key}")

    logger.info("Players retrieved: %s", len(data["elements"]))
    logger.info("Teams retrieved: %s", len(data["teams"]))
    logger.info("Gameweeks retrieved: %s", len(data["events"]))

    return save_raw_data(data, "bootstrap_static", run_id)


def extract_fixtures(run_id: str):
    """Extract Premier League fixtures."""
    data = fetch_api_data("fixtures/")

    if not isinstance(data, list):
        raise ValueError("Expected fixtures endpoint to return a JSON list.")

    logger.info("Fixtures retrieved: %s", len(data))

    return save_raw_data(data, "fixtures", run_id)


def run_extraction():
    """Run the initial extraction pipeline."""
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")

    logger.info("Starting FPL extraction pipeline")

    bootstrap_path = extract_bootstrap_static(run_id)
    fixtures_path = extract_fixtures(run_id)

    logger.info("FPL extraction completed successfully")

    return {
        "run_id": run_id,
        "bootstrap_path": str(bootstrap_path),
        "fixtures_path": str(fixtures_path),
    }


if __name__ == "__main__":
    result = run_extraction()

    print("\nExtraction summary:")
    print(result)
