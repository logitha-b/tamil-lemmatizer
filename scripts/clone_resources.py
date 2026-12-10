#!/usr/bin/env python3
"""Clone all external Tamil NLP repositories needed by AETLN."""
import os
import sys
import subprocess
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

RESOURCES_DIR = Path(__file__).parent.parent / "data" / "resources"

REPOSITORIES = [
    {
        "name": "agarathi",
        "url": "https://github.com/ThaniThamizhAkarathiKalanjiyam/agarathi.git",
        "description": "Thani Thamizh dictionary",
    },
    {
        "name": "tamil-corpus",
        "url": "https://github.com/neechalkaran/Tamil-corpus.git",
        "description": "Tamil text corpus",
    },
    {
        "name": "open-tamil",
        "url": "https://github.com/Ezhil-Language-Foundation/open-tamil.git",
        "description": "Open Tamil NLP library",
    },
    {
        "name": "indic-nlp-library",
        "url": "https://github.com/anoopkunchukuttan/indic_nlp_library",
        "description": "Indic NLP Library",
    },
    {
        "name": "indic-nlp-resources",
        "url": "https://github.com/anoopkunchukuttan/indic_nlp_resources",
        "description": "Indic NLP Resources",
    },
]


def clone_or_update(name: str, url: str, description: str) -> bool:
    target = RESOURCES_DIR / name
    if target.exists():
        logger.info(f"Updating {name} ({description})...")
        result = subprocess.run(
            ["git", "-C", str(target), "pull", "--ff-only"],
            capture_output=True, text=True,
        )
    else:
        logger.info(f"Cloning {name} ({description})...")
        result = subprocess.run(
            ["git", "clone", "--depth=1", url, str(target)],
            capture_output=True, text=True,
        )

    if result.returncode == 0:
        logger.info(f"  {name}: OK")
        return True
    else:
        logger.warning(f"  {name}: FAILED - {result.stderr.strip()}")
        return False


def main() -> None:
    RESOURCES_DIR.mkdir(parents=True, exist_ok=True)
    successes = 0
    for repo in REPOSITORIES:
        if clone_or_update(**repo):
            successes += 1

    logger.info(f"Cloned/updated {successes}/{len(REPOSITORIES)} repositories.")
    if successes < len(REPOSITORIES):
        logger.warning("Some repositories failed. Check network connectivity.")
        sys.exit(1)


if __name__ == "__main__":
    main()
