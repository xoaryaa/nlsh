from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from nlsh.intents.fs import CopyIntent, InfoIntent, MkdirIntent, MoveIntent, TrashIntent

Intent = MoveIntent | CopyIntent | MkdirIntent | TrashIntent | InfoIntent


@dataclass(frozen=True)
class ParseError(Exception):
    message: str


def _clean(s: str) -> str:
    return s.strip().strip('"').strip("'")


def parse_fs_nl(text: str) -> Intent:
    t = text.strip()

    # mkdir / create folder
    m = re.search(r"^(create|make|mkdir)\s+(folder|dir|directory)?\s+(.+)$", t, re.IGNORECASE)
    if m:
        return MkdirIntent(path=Path(_clean(m.group(3))))

    # info
    m = re.search(r"^(info|details|properties)\s+(.+)$", t, re.IGNORECASE)
    if m:
        return InfoIntent(path=Path(_clean(m.group(2))))

    # trash/delete/remove (safe: trash)
    m = re.search(r"^(trash|delete|remove)\s+(.+)$", t, re.IGNORECASE)
    if m:
        return TrashIntent(path=Path(_clean(m.group(2))))

    # cut ... paste ... (MUST come before generic move)
    m = re.search(
        r"^cut\s+(.+?)\s+and\s+paste\s+(?:it\s+)?(?:in|into|to)\s+(.+)$", t, re.IGNORECASE
    )
    if m:
        return MoveIntent(src=Path(_clean(m.group(1))), dst=Path(_clean(m.group(2))))

    # move / cut to ...
    m = re.search(r"^(move|cut)\s+(.+?)\s+(?:to|into|in)\s+(.+)$", t, re.IGNORECASE)
    if m:
        return MoveIntent(src=Path(_clean(m.group(2))), dst=Path(_clean(m.group(3))))

    # copy/duplicate
    m = re.search(r"^(copy|duplicate)\s+(.+?)\s+(?:to|into|in)\s+(.+)$", t, re.IGNORECASE)
    if m:
        return CopyIntent(src=Path(_clean(m.group(2))), dst=Path(_clean(m.group(3))))

    raise ParseError("Sorry, I couldn't parse that yet. Try: move/copy/mkdir/trash/info …")
