"""General utility tools (batch ZIP packaging, QR code generation)."""

from __future__ import annotations

import io
from typing import Any

import qrcode
from PIL import ImageColor

from .common import ToolResult, UploadedItem, bundle_zip, safe_stem


def create_zip(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    if not files:
        raise ValueError("Upload at least 1 file to bundle into a ZIP archive.")
    archive_name = safe_stem(str(opts.get("archive_name", "bundle")), "bundle")
    entries = [(f.filename, f.data) for f in files]
    zip_bytes = bundle_zip(entries)
    return ToolResult(
        data=zip_bytes,
        filename=f"{archive_name}.zip",
        media_type="application/zip",
        details={
            "files_archived": len(entries),
            "input_bytes": sum(len(f.data) for f in files),
            "output_bytes": len(zip_bytes),
        },
    )


def generate_qr_code(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    content = str(opts.get("content", "")).strip()
    if not content:
        raise ValueError("Enter a URL or text to encode as a QR code.")
    box_size = max(4, min(24, int(opts.get("box_size", 10))))
    fg_raw = str(opts.get("fg_color", "#111827")).strip() or "#111827"
    bg_raw = str(opts.get("bg_color", "#FFFFFF")).strip() or "#FFFFFF"

    try:
        fg_color = ImageColor.getrgb(fg_raw)
        bg_color = ImageColor.getrgb(bg_raw)
    except ValueError:
        fg_color = (17, 24, 39)
        bg_color = (255, 255, 255)

    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=box_size,
        border=3,
    )
    qr.add_data(content)
    qr.make(fit=True)
    img = qr.make_image(fill_color=fg_color, back_color=bg_color).convert("RGB")

    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    out_bytes = buf.getvalue()
    return ToolResult(
        data=out_bytes,
        filename="qrcode.png",
        media_type="image/png",
        details={"dimensions": f"{img.size[0]}x{img.size[1]}", "output_bytes": len(out_bytes)},
    )
