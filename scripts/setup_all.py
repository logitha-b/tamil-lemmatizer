#!/usr/bin/env python3
"""
Master setup script — runs all seed and import steps in the correct order.
Usage: python scripts/setup_all.py [--skip-clone] [--skip-corpus]
"""
import asyncio
import subprocess
import sys
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

SCRIPTS_DIR = Path(__file__).parent


def run(script: str) -> bool:
    logger.info(f"Running: {script}")
    result = subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / script)],
        capture_output=False,
    )
    if result.returncode != 0:
        logger.error(f"FAILED: {script}")
        return False
    return True


def main() -> None:
    skip_clone = "--skip-clone" in sys.argv
    skip_corpus = "--skip-corpus" in sys.argv

    steps = []

    if not skip_clone:
        steps.append(("clone_resources.py", True))  # (script, required)

    steps += [
        ("seed_grammar_patterns.py", True),
        ("seed_sandhi_rules.py", True),
        ("seed_transformation_rules.py", True),
        ("seed_admin_user.py", True),
        ("import_dictionary.py", False),
    ]

    if not skip_corpus:
        steps.append(("import_corpus.py", False))

    steps += [
        ("verify_import.py", False),
        ("build_indexes.py", False),
    ]

    failures = []
    for script, required in steps:
        ok = run(script)
        if not ok:
            if required:
                logger.error(f"Required step failed: {script}. Aborting.")
                sys.exit(1)
            else:
                failures.append(script)

    if failures:
        logger.warning(f"Optional steps failed: {failures}")
    else:
        logger.info("All setup steps completed successfully.")


if __name__ == "__main__":
    main()
