import os
import json
import logging
from pathlib import Path

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def load_file(filepath: str) -> str:
    """Read a text file."""
    with open(filepath, 'r', encoding='utf-8') as f:
        return f.read()

def save_json(data: dict, filepath: str):
    """Save dictionary as beautiful JSON."""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4)

def load_json(filepath: str) -> dict:
    """Load JSON file."""
    if not os.path.exists(filepath):
        return {}
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)

def get_project_root() -> Path:
    """Return the absolute path to the project root."""
    return Path(__file__).parent.parent
