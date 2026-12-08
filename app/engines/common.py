"""Shared types and utility helpers for FileForge processing engines."""

from __future__ import annotations

import io
import re
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass(slots=True)
class UploadedItem:
    """In-memory representation of an uploaded file."""

    filename: str
    data: bytes


@dataclass(slots=True)
class ToolResult:
    """Normalized output returned by every tool runner."""

    data: bytes
    filename: str
    media_type: str
    details: dict[str, Any] = field(default_factory=dict)


def safe_stem(filename: str, fallback: str = "document") -> str:
    """Return a filesystem-safe filename stem without extension."""
    stem = Path(filename or fallback).stem
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", stem).strip("._-")
    return cleaned or fallback


def parse_page_ranges(spec: str, total_pages: int) -> list[int]:
    """Parse 1-based page range strings like '1-3, 5, 8-' into sorted unique 0-based indices."""
    if total_pages <= 0:
        raise ValueError("Document has no pages.")

    raw = (spec or "").strip()
    if not raw or raw.lower() == "all":
        return list(range(total_pages))

    indices: list[int] = []
    seen: set[int] = set()

    for part in raw.split(","):
        token = part.strip()
        if not token:
            continue
        if "-" in token:
            bounds = token.split("-", 1)
            start_str, end_str = bounds[0].strip(), bounds[1].strip()
            start = int(start_str) if start_str else 1
            end = int(end_str) if end_str else total_pages
            if start < 1 or end > total_pages or start > end:
                raise ValueError(
                    f"Page range '{token}' is invalid for a {total_pages}-page document."
                )
            for page_num in range(start, end + 1):
                idx = page_num - 1
                if idx not in seen:
                    seen.add(idx)
                    indices.append(idx)
        else:
            page_num = int(token)
            if page_num < 1 or page_num > total_pages:
                raise ValueError(
                    f"Page {page_num} is out of range (1-{total_pages})."
                )
            idx = page_num - 1
            if idx not in seen:
                seen.add(idx)
                indices.append(idx)

    if not indices:
        raise ValueError("No valid pages selected.")
    return indices


def bundle_zip(items: list[tuple[str, bytes]]) -> bytes:
    """Create an in-memory deflated ZIP archive from (filename, bytes) pairs."""
    buf = io.BytesIO()
    used_names: dict[str, int] = {}
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name, content in items:
            safe_name = name.replace("\\", "/").lstrip("/") or "file"
            count = used_names.get(safe_name, 0)
            used_names[safe_name] = count + 1
            if count > 0:
                p = Path(safe_name)
                safe_name = f"{p.stem}_{count}{p.suffix}"
            zf.writestr(safe_name, content)
    return buf.getvalue()


def parse_hex_color(hex_color: str, default: tuple[float, float, float] = (0.5, 0.5, 0.5)) -> tuple[float, float, float]:
    """Convert '#RRGGBB' into normalized (r, g, b) floats in [0.0, 1.0]."""
    raw = (hex_color or "").strip().lstrip("#")
    if len(raw) == 3:
        raw = "".join(c * 2 for c in raw)
    if len(raw) != 6:
        return default
    try:
        return (
            int(raw[0:2], 16) / 255.0,
            int(raw[2:4], 16) / 255.0,
            int(raw[4:6], 16) / 255.0,
        )
    except ValueError:
        return default
