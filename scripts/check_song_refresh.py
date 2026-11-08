"""Fail closed if a song refresh empties lists or edits non-song content."""

import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PAGES = {
    "songs.html": ("SONGS",),
    "the-all-80s-hits-station.html": ("SONGS",),
    "the-all-70s-no-disco-hits-station.html": ("SONGS",),
    "the-classic-rock-station.html": ("SONGS",),
    "the-all-oldies-hits-station.html": ("SONGS",),
    "i-want-my-mtv/index.html": ("MTV_SETLIST", "MTV_COUNT", "MTV_DATE"),
}
CACHES = tuple(f"cache/songs-{key}.html" for key in ("all", "80s", "70s", "classic", "oldies"))
ALLOWED = set(PAGES) | set(CACHES) | {"cache/songs-hash.json"}


def validate_paths(paths):
    unexpected = set(paths) - ALLOWED
    if unexpected:
        raise ValueError(f"Non-song files changed: {sorted(unexpected)}")


def strip_regions(text, regions):
    for name in regions:
        start, end = f"<!-- BEGIN_{name} -->", f"<!-- END_{name} -->"
        if text.count(start) != 1 or text.count(end) != 1:
            raise ValueError(f"Missing or duplicate {name} markers")
        text, count = re.subn(re.escape(start) + r".*?" + re.escape(end),
                             start + end, text, flags=re.S)
        if count != 1:
            raise ValueError(f"Invalid {name} marker order")
    return text


def validate_page(before, after, regions):
    if strip_regions(before, regions) != strip_regions(after, regions):
        raise ValueError("Page content changed outside generated song regions")
    name = regions[0]
    region = after.split(f"<!-- BEGIN_{name} -->", 1)[1].split(f"<!-- END_{name} -->", 1)[0]
    expected = 'class="song-title"' if name == "MTV_SETLIST" else 'class="bandhelper_name"'
    if expected not in region:
        raise ValueError(f"Empty or invalid {name} list")


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT).decode("utf-8")


def main():
    validate_paths(git("diff", "--name-only", "HEAD").splitlines())
    for page, regions in PAGES.items():
        validate_page(git("show", f"HEAD:{page}"), (ROOT / page).read_text(encoding="utf-8"), regions)
    for cache in CACHES:
        if 'class="bandhelper_name"' not in (ROOT / cache).read_text(encoding="utf-8"):
            raise ValueError(f"Empty or invalid cache: {cache}")
    hashes = json.loads((ROOT / "cache/songs-hash.json").read_text(encoding="utf-8"))
    if not isinstance(hashes, dict):
        raise ValueError("Invalid song hash cache")
    print("Validated six nonempty song lists; all changes limited to song content.")


if __name__ == "__main__":
    main()
