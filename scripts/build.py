#!/usr/bin/env python3
"""Build the school meal calendar site from current menus."""

import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from zoneinfo import ZoneInfo


ROOT = Path(__file__).resolve().parent.parent
DISTRICT_ID = 3374
FEEDS = (
    # The district links all three elementary schools to Breton Downs' breakfast menu.
    ("elementary-breakfast", 16932, "breakfast", 137777, "Elementary Breakfast"),
    ("breton-downs-lunch", 16932, "lunch", 137603, "Breton Downs Lunch"),
    ("lakeside-lunch", 16933, "lunch", 137622, "Lakeside Lunch"),
    ("wealthy-lunch", 16934, "lunch", 137624, "Wealthy Lunch"),
    ("middle-school-breakfast", 16935, "breakfast", 124802, "Middle School Breakfast"),
    ("middle-school-lunch", 16935, "lunch", 124803, "Middle School Lunch"),
    ("high-school-breakfast", 16936, "breakfast", 124806, "High School Breakfast"),
    ("high-school-lunch", 16936, "lunch", 124805, "High School Lunch"),
)


def build_feed(destination, school_id, meal, menu_id, label):
    command = [
        "school-menu",
        "--district-id", str(DISTRICT_ID),
        "--school-id", str(school_id),
        "--meal", meal,
        "--prefix", label,
        "--calendar-name", label,
        "--output", str(destination),
    ]
    result = subprocess.run(command, text=True, capture_output=True)
    if result.returncode and result.stderr.rstrip().endswith("choose one with --menu-id"):
        result = subprocess.run(
            [*command, "--menu-id", str(menu_id)], text=True, capture_output=True
        )
    if result.returncode:
        raise RuntimeError(f"{destination.name}: {result.stderr.strip()}")
    if not destination.is_file() or not destination.stat().st_size:
        raise RuntimeError(f"{destination.name}: school-menu produced no output")


def build_site():
    output = ROOT / "_site"
    with TemporaryDirectory(prefix=".site-build-", dir=ROOT) as temporary:
        staging = Path(temporary) / "site"
        shutil.copytree(
            ROOT / "docs",
            staging,
            ignore=shutil.ignore_patterns("feeds"),
        )
        index = staging / "index.html"
        template = index.read_text(encoding="utf-8")
        if template.count("{{UPDATED}}") != 1:
            raise RuntimeError("docs/index.html must contain one {{UPDATED}} placeholder")

        site_url = os.environ.get("SITE_URL", "https://tom-pavlak.github.io/egr-menus-ics")
        template = template.replace("{{SITE_URL}}", site_url.rstrip("/"))

        feeds = staging / "feeds"
        feeds.mkdir()
        for slug, school_id, meal, menu_id, label in FEEDS:
            build_feed(feeds / f"{slug}.ics", school_id, meal, menu_id, label)

        updated = datetime.now(ZoneInfo("America/Detroit"))
        timestamp = updated.strftime("%B ") + str(updated.day) + updated.strftime(", %Y at ")
        timestamp += updated.strftime("%I:%M %p %Z").lstrip("0")
        index.write_text(template.replace("{{UPDATED}}", timestamp), encoding="utf-8")

        previous = Path(temporary) / "previous-site"
        if output.exists() or output.is_symlink():
            output.rename(previous)
        try:
            staging.rename(output)
        except OSError:
            if previous.exists() or previous.is_symlink():
                previous.rename(output)
            raise


if __name__ == "__main__":
    try:
        build_site()
    except (OSError, RuntimeError) as error:
        sys.exit(f"Build failed: {error}")
