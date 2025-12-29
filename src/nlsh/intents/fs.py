from __future__ import annotations

from pathlib import Path
from typing import Literal

from pydantic import BaseModel


class MoveIntent(BaseModel):
    action: Literal["move"] = "move"
    src: Path
    dst: Path
    overwrite: bool = False


class CopyIntent(BaseModel):
    action: Literal["copy"] = "copy"
    src: Path
    dst: Path
    overwrite: bool = False


class TrashIntent(BaseModel):
    action: Literal["trash"] = "trash"
    path: Path


class MkdirIntent(BaseModel):
    action: Literal["mkdir"] = "mkdir"
    path: Path
    parents: bool = True
    exist_ok: bool = True


class InfoIntent(BaseModel):
    action: Literal["info"] = "info"
    path: Path
