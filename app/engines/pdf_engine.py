"""PDF processing engine powered by PyMuPDF (fitz) and Pillow."""

from __future__ import annotations

import datetime as dt
import io
import re
from typing import Any

import pymupdf as fitz
from PIL import Image, ImageChops, ImageEnhance, ImageOps
from pypdf import PdfReader, PdfWriter

from .common import (
    ToolResult,
    UploadedItem,
    bundle_zip,
    parse_hex_color,
    parse_page_ranges,
    safe_stem,
)

PAGE_DIMENSIONS_PT: dict[str, tuple[float, float]] = {
    "a4": (595.28, 841.89),
    "letter": (612.0, 792.0),
}


def _open_pdf(item: UploadedItem) -> fitz.Document:
    try:
        doc = fitz.open(stream=item.data, filetype="pdf")
    except Exception as exc:
        raise ValueError(f"Could not open '{item.filename}' as a valid PDF.") from exc
    if doc.needs_pass:
        raise ValueError(
            f"'{item.filename}' is password-protected. Unlock it first with Unlock PDF."
        )
    if doc.page_count == 0:
        raise ValueError(f"'{item.filename}' contains zero pages.")
    return doc


def merge_pdfs(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    if len(files) < 2:
        raise ValueError("Upload at least 2 PDF files to merge.")

    merged = fitz.open()
    total_input_bytes = sum(len(f.data) for f in files)
    try:
        for item in files:
            src = _open_pdf(item)
            try:
                merged.insert_pdf(src)
            finally:
                src.close()
        out_bytes = merged.tobytes(garbage=3, deflate=True)
        page_count = merged.page_count
    finally:
        merged.close()

    stem = safe_stem(files[0].filename, "merged")
    return ToolResult(
        data=out_bytes,
        filename=f"{stem}_merged.pdf",
        media_type="application/pdf",
        details={
            "files_merged": len(files),
            "pages": page_count,
            "input_bytes": total_input_bytes,
            "output_bytes": len(out_bytes),
        },
    )


def split_pdf(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    item = files[0]
    mode = str(opts.get("mode", "all")).lower()
    pages_spec = str(opts.get("pages", "")).strip()
    stem = safe_stem(item.filename)

    src = _open_pdf(item)
    try:
        total = src.page_count
        if mode == "extract":
            if not pages_spec:
                raise ValueError("Enter page numbers or ranges to extract (e.g., 1-3, 5).")
            indices = parse_page_ranges(pages_spec, total)
            out_doc = fitz.open()
            try:
                for idx in indices:
                    out_doc.insert_pdf(src, from_page=idx, to_page=idx)
                out_bytes = out_doc.tobytes(garbage=3, deflate=True)
            finally:
                out_doc.close()
            return ToolResult(
                data=out_bytes,
                filename=f"{stem}_extracted.pdf",
                media_type="application/pdf",
                details={"pages_extracted": len(indices), "total_pages": total},
            )

        # Default mode: split every page into separate PDFs in a ZIP
        indices = parse_page_ranges(pages_spec, total) if pages_spec else list(range(total))
        entries: list[tuple[str, bytes]] = []
        for idx in indices:
            page_doc = fitz.open()
            try:
                page_doc.insert_pdf(src, from_page=idx, to_page=idx)
                entries.append(
                    (f"{stem}_page_{idx + 1:03d}.pdf", page_doc.tobytes(garbage=3, deflate=True))
                )
            finally:
                page_doc.close()

        zip_bytes = bundle_zip(entries)
        return ToolResult(
            data=zip_bytes,
            filename=f"{stem}_split_pages.zip",
            media_type="application/zip",
            details={"files_created": len(entries), "total_pages": total},
        )
    finally:
        src.close()


def remove_pages(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    item = files[0]
    pages_spec = str(opts.get("pages", "")).strip()
    if not pages_spec:
        raise ValueError("Specify pages to remove (e.g., 2, 4-5).")

    src = _open_pdf(item)
    try:
        total = src.page_count
        to_remove = set(parse_page_ranges(pages_spec, total))
        if len(to_remove) >= total:
            raise ValueError("You cannot remove every page from the PDF.")
        keep = [i for i in range(total) if i not in to_remove]
        out_doc = fitz.open()
        try:
            for idx in keep:
                out_doc.insert_pdf(src, from_page=idx, to_page=idx)
            out_bytes = out_doc.tobytes(garbage=3, deflate=True)
        finally:
            out_doc.close()
        stem = safe_stem(item.filename)
        return ToolResult(
            data=out_bytes,
            filename=f"{stem}_trimmed.pdf",
            media_type="application/pdf",
            details={
                "removed_pages": len(to_remove),
                "remaining_pages": len(keep),
            },
        )
    finally:
        src.close()


def rotate_pdf(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    item = files[0]
    angle = int(opts.get("angle", 90))
    if angle not in (90, 180, 270):
        raise ValueError("Rotation angle must be 90, 180, or 270 degrees.")
    pages_spec = str(opts.get("pages", "all")).strip()

    src = _open_pdf(item)
    try:
        indices = parse_page_ranges(pages_spec, src.page_count)
        for idx in indices:
            page = src[idx]
            page.set_rotation((page.rotation + angle) % 360)
        out_bytes = src.tobytes(garbage=3, deflate=True)
        stem = safe_stem(item.filename)
        return ToolResult(
            data=out_bytes,
            filename=f"{stem}_rotated.pdf",
            media_type="application/pdf",
            details={"rotated_pages": len(indices), "angle": angle},
        )
    finally:
        src.close()


def compress_pdf(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    item = files[0]
    level = str(opts.get("level", "medium")).lower()
    profiles = {
        "low": {"max_dim": 2000, "quality": 82},
        "medium": {"max_dim": 1400, "quality": 65},
        "high": {"max_dim": 1000, "quality": 45},
    }
    profile = profiles.get(level, profiles["medium"])

    doc = _open_pdf(item)
    try:
        seen_xrefs: set[int] = set()
        images_recompressed = 0
        for page in doc:
            for img_info in page.get_images(full=True):
                xref = img_info[0]
                if xref in seen_xrefs:
                    continue
                seen_xrefs.add(xref)
                try:
                    extracted = doc.extract_image(xref)
                    img_bytes = extracted.get("image")
                    if not img_bytes or extracted.get("smask", 0) != 0:
                        continue
                    pil_img = Image.open(io.BytesIO(img_bytes))
                    if pil_img.mode not in ("RGB", "L"):
                        pil_img = pil_img.convert("RGB")
                    max_dim = profile["max_dim"]
                    if max(pil_img.size) > max_dim:
                        pil_img.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
                    buf = io.BytesIO()
                    pil_img.save(
                        buf,
                        format="JPEG",
                        quality=profile["quality"],
                        optimize=True,
                    )
                    new_bytes = buf.getvalue()
                    if len(new_bytes) < len(img_bytes):
                        page.replace_image(xref, stream=new_bytes)
                        images_recompressed += 1
                except Exception:
                    continue

        candidate = doc.tobytes(garbage=4, deflate=True, clean=True)
    finally:
        doc.close()

    # Ensure stream-only optimization fallback if image recompression didn't help
    if len(candidate) > len(item.data):
        doc2 = _open_pdf(item)
        try:
            stream_only = doc2.tobytes(garbage=4, deflate=True, clean=True)
        finally:
            doc2.close()
        out_bytes = stream_only if len(stream_only) <= len(item.data) else item.data
    else:
        out_bytes = candidate

    saved_pct = (
        round((1 - len(out_bytes) / len(item.data)) * 100, 1)
        if len(item.data) > 0
        else 0.0
    )
    stem = safe_stem(item.filename)
    return ToolResult(
        data=out_bytes,
        filename=f"{stem}_compressed.pdf",
        media_type="application/pdf",
        details={
            "level": level,
            "images_recompressed": images_recompressed,
            "input_bytes": len(item.data),
            "output_bytes": len(out_bytes),
            "saved_percent": saved_pct,
        },
    )


def pdf_to_images(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    item = files[0]
    fmt = str(opts.get("format", "jpg")).lower()
    if fmt not in ("jpg", "jpeg", "png"):
        fmt = "jpg"
    ext = "jpg" if fmt in ("jpg", "jpeg") else "png"
    dpi = max(72, min(300, int(opts.get("dpi", 150))))
    pages_spec = str(opts.get("pages", "all")).strip()

    doc = _open_pdf(item)
    try:
        indices = parse_page_ranges(pages_spec, doc.page_count)
        zoom = dpi / 72.0
        matrix = fitz.Matrix(zoom, zoom)
        rendered: list[tuple[str, bytes]] = []
        stem = safe_stem(item.filename)

        for idx in indices:
            pix = doc[idx].get_pixmap(matrix=matrix, alpha=False)
            pil_img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
            buf = io.BytesIO()
            if ext == "jpg":
                pil_img.save(buf, format="JPEG", quality=90, optimize=True)
            else:
                pil_img.save(buf, format="PNG", optimize=True)
            rendered.append((f"{stem}_page_{idx + 1:03d}.{ext}", buf.getvalue()))
    finally:
        doc.close()

    if len(rendered) == 1:
        name, img_bytes = rendered[0]
        return ToolResult(
            data=img_bytes,
            filename=name,
            media_type="image/jpeg" if ext == "jpg" else "image/png",
            details={"pages_converted": 1, "dpi": dpi, "format": ext},
        )

    return ToolResult(
        data=bundle_zip(rendered),
        filename=f"{safe_stem(item.filename)}_images.zip",
        media_type="application/zip",
        details={"pages_converted": len(rendered), "dpi": dpi, "format": ext},
    )


def images_to_pdf(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    if not files:
        raise ValueError("Upload at least 1 image file.")

    page_size = str(opts.get("page_size", "a4")).lower()
    margin_name = str(opts.get("margin", "small")).lower()
    margin_pt = {"none": 0.0, "small": 24.0, "medium": 48.0}.get(margin_name, 24.0)

    doc = fitz.open()
    try:
        for item in files:
            try:
                pil_img = Image.open(io.BytesIO(item.data))
                pil_img = ImageOps.exif_transpose(pil_img)
                if pil_img.mode in ("RGBA", "LA", "P"):
                    bg = Image.new("RGB", pil_img.size, (255, 255, 255))
                    rgba = pil_img.convert("RGBA")
                    bg.paste(rgba, mask=rgba.split()[3])
                    pil_img = bg
                elif pil_img.mode != "RGB":
                    pil_img = pil_img.convert("RGB")
            except Exception as exc:
                raise ValueError(f"Could not read '{item.filename}' as an image.") from exc

            img_buf = io.BytesIO()
            pil_img.save(img_buf, format="JPEG", quality=92, optimize=True)
            img_bytes = img_buf.getvalue()
            w_px, h_px = pil_img.size

            if page_size == "fit":
                pw = float(w_px) * 0.75
                ph = float(h_px) * 0.75
                page = doc.new_page(width=pw, height=ph)
                rect = fitz.Rect(0, 0, pw, ph)
            else:
                pw, ph = PAGE_DIMENSIONS_PT.get(page_size, PAGE_DIMENSIONS_PT["a4"])
                if w_px > h_px:
                    pw, ph = ph, pw
                page = doc.new_page(width=pw, height=ph)
                avail_w = max(10.0, pw - 2 * margin_pt)
                avail_h = max(10.0, ph - 2 * margin_pt)
                scale = min(avail_w / w_px, avail_h / h_px)
                draw_w = w_px * scale
                draw_h = h_px * scale
                x0 = (pw - draw_w) / 2.0
                y0 = (ph - draw_h) / 2.0
                rect = fitz.Rect(x0, y0, x0 + draw_w, y0 + draw_h)

            page.insert_image(rect, stream=img_bytes)

        out_bytes = doc.tobytes(garbage=3, deflate=True)
    finally:
        doc.close()

    stem = safe_stem(files[0].filename, "images")
    return ToolResult(
        data=out_bytes,
        filename=f"{stem}_converted.pdf",
        media_type="application/pdf",
        details={"images_combined": len(files), "page_size": page_size},
    )


def watermark_pdf(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    item = files[0]
    text = str(opts.get("text", "CONFIDENTIAL")).strip()
    if not text:
        raise ValueError("Watermark text cannot be empty.")
    font_size = max(12.0, min(120.0, float(opts.get("font_size", 42))))
    opacity = max(0.08, min(0.9, float(opts.get("opacity", 0.25))))
    color = parse_hex_color(str(opts.get("color", "#64748B")))

    doc = _open_pdf(item)
    try:
        for page in doc:
            rect = page.rect
            box = fitz.Rect(
                rect.width * 0.08,
                rect.height * 0.35,
                rect.width * 0.92,
                rect.height * 0.65,
            )
            page.insert_textbox(
                box,
                text,
                fontsize=font_size,
                fontname="helv",
                color=color,
                fill_opacity=opacity,
                align=fitz.TEXT_ALIGN_CENTER,
            )
        out_bytes = doc.tobytes(garbage=3, deflate=True)
        page_count = doc.page_count
    finally:
        doc.close()

    stem = safe_stem(item.filename)
    return ToolResult(
        data=out_bytes,
        filename=f"{stem}_watermarked.pdf",
        media_type="application/pdf",
        details={"pages_watermarked": page_count, "text": text},
    )


def add_page_numbers(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    item = files[0]
    position = str(opts.get("position", "bottom-center")).lower()
    fmt = str(opts.get("format", "number_of_total")).lower()
    start_from = max(1, int(opts.get("start_from", 1)))
    font_size = max(8.0, min(24.0, float(opts.get("font_size", 11))))

    doc = _open_pdf(item)
    try:
        total = doc.page_count
        for i, page in enumerate(doc):
            num = start_from + i
            if fmt == "number_only":
                label = str(num)
            elif fmt == "page_x_of_y":
                label = f"Page {num} of {start_from + total - 1}"
            else:
                label = f"{num} / {start_from + total - 1}"

            r = page.rect
            margin_x = 32.0
            margin_y = 20.0
            is_top = position.startswith("top")
            y0 = margin_y if is_top else r.height - margin_y - font_size - 6
            y1 = y0 + font_size + 8

            if position.endswith("left"):
                align = fitz.TEXT_ALIGN_LEFT
            elif position.endswith("right"):
                align = fitz.TEXT_ALIGN_RIGHT
            else:
                align = fitz.TEXT_ALIGN_CENTER

            box = fitz.Rect(margin_x, y0, r.width - margin_x, y1)
            page.insert_textbox(
                box,
                label,
                fontsize=font_size,
                fontname="helv",
                color=(0.2, 0.23, 0.28),
                align=align,
            )
        out_bytes = doc.tobytes(garbage=3, deflate=True)
    finally:
        doc.close()

    stem = safe_stem(item.filename)
    return ToolResult(
        data=out_bytes,
        filename=f"{stem}_numbered.pdf",
        media_type="application/pdf",
        details={"pages_numbered": total, "position": position},
    )


def protect_pdf(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    item = files[0]
    password = str(opts.get("password", "")).strip()
    if len(password) < 3:
        raise ValueError("Password must be at least 3 characters long.")

    doc = _open_pdf(item)
    try:
        perm = (
            fitz.PDF_PERM_PRINT
            | fitz.PDF_PERM_ACCESSIBILITY
            | fitz.PDF_PERM_COPY
        )
        out_bytes = doc.tobytes(
            encryption=fitz.PDF_ENCRYPT_AES_256,
            user_pw=password,
            owner_pw=password,
            permissions=perm,
            garbage=3,
            deflate=True,
        )
        pages = doc.page_count
    finally:
        doc.close()

    stem = safe_stem(item.filename)
    return ToolResult(
        data=out_bytes,
        filename=f"{stem}_protected.pdf",
        media_type="application/pdf",
        details={"pages": pages, "encryption": "AES-256"},
    )


def unlock_pdf(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    item = files[0]
    password = str(opts.get("password", ""))
    try:
        doc = fitz.open(stream=item.data, filetype="pdf")
    except Exception as exc:
        raise ValueError(f"Could not open '{item.filename}' as a PDF.") from exc

    try:
        if doc.needs_pass:
            if not password or not doc.authenticate(password):
                raise ValueError("Incorrect PDF password.")
        out_bytes = doc.tobytes(encryption=fitz.PDF_ENCRYPT_NONE, garbage=3, deflate=True)
        pages = doc.page_count
    finally:
        doc.close()

    stem = safe_stem(item.filename)
    return ToolResult(
        data=out_bytes,
        filename=f"{stem}_unlocked.pdf",
        media_type="application/pdf",
        details={"pages": pages, "decrypted": True},
    )


def extract_pdf_text(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    item = files[0]
    pages_spec = str(opts.get("pages", "all")).strip()
    as_markdown = str(opts.get("format", "txt")).lower() == "md"

    doc = _open_pdf(item)
    try:
        indices = parse_page_ranges(pages_spec, doc.page_count)
        chunks: list[str] = []
        for idx in indices:
            text = doc[idx].get_text("text").strip()
            header = f"## Page {idx + 1}" if as_markdown else f"--- Page {idx + 1} ---"
            chunks.append(f"{header}\n\n{text}" if text else f"{header}\n\n(No selectable text)")
        output_text = "\n\n".join(chunks) + "\n"
    finally:
        doc.close()

    ext = "md" if as_markdown else "txt"
    stem = safe_stem(item.filename)
    return ToolResult(
        data=output_text.encode("utf-8"),
        filename=f"{stem}_text.{ext}",
        media_type="text/markdown; charset=utf-8" if as_markdown else "text/plain; charset=utf-8",
        details={"pages_extracted": len(indices), "characters": len(output_text)},
    )


def organize_pdf(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    item = files[0]
    mode = str(opts.get("mode", "custom")).lower()
    order_spec = str(opts.get("order", "")).strip()

    src = _open_pdf(item)
    try:
        total = src.page_count
        if mode == "reverse":
            indices = list(reversed(range(total)))
        elif mode == "odd_only":
            indices = [i for i in range(total) if (i + 1) % 2 == 1]
        elif mode == "even_only":
            indices = [i for i in range(total) if (i + 1) % 2 == 0]
        else:
            if not order_spec:
                raise ValueError("Enter a page order (e.g. 3, 1, 2 or 2-4, 1).")
            indices = []
            for part in order_spec.split(","):
                tok = part.strip()
                if not tok:
                    continue
                if "-" in tok:
                    a_s, b_s = tok.split("-", 1)
                    a = int(a_s.strip()) if a_s.strip() else 1
                    b = int(b_s.strip()) if b_s.strip() else total
                    if a < 1 or b < 1 or a > total or b > total:
                        raise ValueError(f"Range '{tok}' is out of bounds (1-{total}).")
                    step = 1 if a <= b else -1
                    for p in range(a, b + step, step):
                        indices.append(p - 1)
                else:
                    p = int(tok)
                    if p < 1 or p > total:
                        raise ValueError(f"Page {p} is out of bounds (1-{total}).")
                    indices.append(p - 1)

        if not indices:
            raise ValueError("No pages selected in the organized output.")

        out_doc = fitz.open()
        try:
            for idx in indices:
                out_doc.insert_pdf(src, from_page=idx, to_page=idx)
            out_bytes = out_doc.tobytes(garbage=3, deflate=True)
        finally:
            out_doc.close()
    finally:
        src.close()

    stem = safe_stem(item.filename)
    return ToolResult(
        data=out_bytes,
        filename=f"{stem}_organized.pdf",
        media_type="application/pdf",
        details={"output_pages": len(indices), "mode": mode},
    )


def repair_pdf(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    item = files[0]
    out_bytes: bytes | None = None
    pages = 0
    method = "pymupdf"

    try:
        doc = fitz.open(stream=item.data, filetype="pdf")
        try:
            if doc.needs_pass:
                raise ValueError("Cannot repair a password-protected PDF. Unlock it first.")
            pages = doc.page_count
            out_bytes = doc.tobytes(garbage=4, deflate=True, clean=True)
        finally:
            doc.close()
    except ValueError:
        raise
    except Exception:
        out_bytes = None

    if out_bytes is None:
        try:
            reader = PdfReader(io.BytesIO(item.data), strict=False)
            writer = PdfWriter()
            for page in reader.pages:
                writer.add_page(page)
            buf = io.BytesIO()
            writer.write(buf)
            out_bytes = buf.getvalue()
            pages = len(reader.pages)
            method = "pypdf-recovery"
        except Exception as exc:
            raise ValueError(f"Could not repair '{item.filename}': file structure is unreadable.") from exc

    stem = safe_stem(item.filename)
    return ToolResult(
        data=out_bytes,
        filename=f"{stem}_repaired.pdf",
        media_type="application/pdf",
        details={"pages": pages, "engine": method, "output_bytes": len(out_bytes)},
    )


def crop_pdf(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    item = files[0]
    mode = str(opts.get("mode", "auto")).lower()
    margin_pct = max(0.0, min(40.0, float(opts.get("margin_percent", 8))))
    padding_pt = max(0.0, min(72.0, float(opts.get("padding", 12))))

    doc = _open_pdf(item)
    try:
        cropped_pages = 0
        for page in doc:
            mb = page.mediabox
            if mode == "auto":
                pix = page.get_pixmap(matrix=fitz.Matrix(1, 1), alpha=False)
                img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
                # Invert so non-white content becomes > 0 for getbbox()
                inv = ImageOps.invert(img.convert("L")).point(lambda v: 255 if v > 15 else 0)
                bbox = inv.getbbox()
                if bbox:
                    sx = mb.width / max(1, pix.width)
                    sy = mb.height / max(1, pix.height)
                    x0 = max(mb.x0, mb.x0 + bbox[0] * sx - padding_pt)
                    y0 = max(mb.y0, mb.y0 + bbox[1] * sy - padding_pt)
                    x1 = min(mb.x1, mb.x0 + bbox[2] * sx + padding_pt)
                    y1 = min(mb.y1, mb.y0 + bbox[3] * sy + padding_pt)
                    if x1 - x0 > 20 and y1 - y0 > 20:
                        page.set_cropbox(fitz.Rect(x0, y0, x1, y1))
                        cropped_pages += 1
            else:
                dx = mb.width * (margin_pct / 100.0)
                dy = mb.height * (margin_pct / 100.0)
                rect = fitz.Rect(mb.x0 + dx, mb.y0 + dy, mb.x1 - dx, mb.y1 - dy)
                if rect.width > 20 and rect.height > 20:
                    page.set_cropbox(rect)
                    cropped_pages += 1
        out_bytes = doc.tobytes(garbage=3, deflate=True)
        total = doc.page_count
    finally:
        doc.close()

    stem = safe_stem(item.filename)
    return ToolResult(
        data=out_bytes,
        filename=f"{stem}_cropped.pdf",
        media_type="application/pdf",
        details={"pages_cropped": cropped_pages, "total_pages": total, "mode": mode},
    )


def redact_pdf(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    item = files[0]
    keywords_raw = str(opts.get("keywords", "")).strip()
    preset = str(opts.get("preset", "none")).lower()

    terms = [t.strip() for t in keywords_raw.split(",") if t.strip()]
    if not terms and preset == "none":
        raise ValueError("Enter keywords to redact or select an auto-redaction pattern.")

    regex_patterns: dict[str, re.Pattern[str]] = {
        "emails": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
        "phones": re.compile(r"(?:\+?\d[\d\s().-]{7,}\d)"),
    }

    doc = _open_pdf(item)
    redactions = 0
    try:
        for page in doc:
            page_hits = 0
            for term in terms:
                for rect in page.search_for(term):
                    page.add_redact_annot(rect, fill=(0, 0, 0))
                    page_hits += 1

            patterns_to_run = (
                list(regex_patterns.values())
                if preset == "emails_and_phones"
                else ([regex_patterns[preset]] if preset in regex_patterns else [])
            )
            if patterns_to_run:
                text = page.get_text("text")
                matched_strings: set[str] = set()
                for pat in patterns_to_run:
                    matched_strings.update(m.group(0).strip() for m in pat.finditer(text) if m.group(0).strip())
                for matched in matched_strings:
                    for rect in page.search_for(matched):
                        page.add_redact_annot(rect, fill=(0, 0, 0))
                        page_hits += 1

            if page_hits > 0:
                page.apply_redactions()
                redactions += page_hits

        out_bytes = doc.tobytes(garbage=4, deflate=True, clean=True)
        total = doc.page_count
    finally:
        doc.close()

    stem = safe_stem(item.filename)
    return ToolResult(
        data=out_bytes,
        filename=f"{stem}_redacted.pdf",
        media_type="application/pdf",
        details={"redactions_applied": redactions, "pages": total},
    )


def sign_pdf(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    item = files[0]
    signer = str(opts.get("signer", "Signed")).strip()
    if not signer:
        raise ValueError("Enter a signature name or text.")
    include_date = str(opts.get("include_date", "true")).lower() in ("true", "1", "yes")
    position = str(opts.get("position", "bottom-right")).lower()
    target_pages = str(opts.get("target_pages", "last")).lower()
    color = parse_hex_color(str(opts.get("color", "#1E3A8A")), default=(0.12, 0.23, 0.54))

    doc = _open_pdf(item)
    try:
        total = doc.page_count
        if target_pages == "first":
            indices = [0]
        elif target_pages == "all":
            indices = list(range(total))
        else:
            indices = [total - 1]

        stamp_lines = [signer]
        if include_date:
            stamp_lines.append(f"Signed {dt.date.today().isoformat()}")
        stamp_text = "\n".join(stamp_lines)

        box_w, box_h = 185.0, 52.0
        margin = 28.0
        for idx in indices:
            page = doc[idx]
            r = page.rect
            if position == "bottom-left":
                rect = fitz.Rect(margin, r.height - margin - box_h, margin + box_w, r.height - margin)
            elif position == "bottom-center":
                x0 = (r.width - box_w) / 2.0
                rect = fitz.Rect(x0, r.height - margin - box_h, x0 + box_w, r.height - margin)
            elif position == "top-right":
                rect = fitz.Rect(r.width - margin - box_w, margin, r.width - margin, margin + box_h)
            else:
                rect = fitz.Rect(r.width - margin - box_w, r.height - margin - box_h, r.width - margin, r.height - margin)

            page.draw_rect(rect, color=color, fill=(0.97, 0.98, 1.0), fill_opacity=0.85, width=1.1)
            inner = fitz.Rect(rect.x0 + 8, rect.y0 + 8, rect.x1 - 8, rect.y1 - 6)
            page.insert_textbox(
                inner,
                stamp_text,
                fontsize=12,
                fontname="tiit",
                color=color,
                align=fitz.TEXT_ALIGN_CENTER,
            )

        out_bytes = doc.tobytes(garbage=3, deflate=True)
    finally:
        doc.close()

    stem = safe_stem(item.filename)
    return ToolResult(
        data=out_bytes,
        filename=f"{stem}_signed.pdf",
        media_type="application/pdf",
        details={"signed_pages": len(indices), "position": position},
    )


def flatten_pdf(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    item = files[0]
    mode = str(opts.get("mode", "flatten_annotations")).lower()
    dpi = max(72, min(220, int(opts.get("dpi", 150))))

    doc = _open_pdf(item)
    try:
        total = doc.page_count
        if mode == "flatten_annotations":
            if hasattr(doc, "bake"):
                doc.bake()
            out_bytes = doc.tobytes(garbage=4, deflate=True, clean=True)
        else:
            # Rasterize pages (color or grayscale) into a flat image-backed PDF
            grayscale = mode == "grayscale"
            out_doc = fitz.open()
            matrix = fitz.Matrix(dpi / 72.0, dpi / 72.0)
            try:
                for page in doc:
                    cs = fitz.csGRAY if grayscale else fitz.csRGB
                    pix = page.get_pixmap(matrix=matrix, colorspace=cs, alpha=False)
                    pil_img = Image.frombytes("L" if grayscale else "RGB", (pix.width, pix.height), pix.samples)
                    buf = io.BytesIO()
                    pil_img.save(buf, format="JPEG", quality=88, optimize=True)
                    new_page = out_doc.new_page(width=page.rect.width, height=page.rect.height)
                    new_page.insert_image(new_page.rect, stream=buf.getvalue())
                out_bytes = out_doc.tobytes(garbage=3, deflate=True)
            finally:
                out_doc.close()
    finally:
        doc.close()

    stem = safe_stem(item.filename)
    return ToolResult(
        data=out_bytes,
        filename=f"{stem}_{'grayscale' if mode == 'grayscale' else 'flattened'}.pdf",
        media_type="application/pdf",
        details={"pages": total, "mode": mode},
    )


def compare_pdfs(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    if len(files) != 2:
        raise ValueError("Upload exactly 2 PDF files to compare.")

    doc_a = _open_pdf(files[0])
    doc_b = _open_pdf(files[1])
    out_doc = fitz.open()
    changed_pages = 0
    try:
        max_pages = max(doc_a.page_count, doc_b.page_count)
        matrix = fitz.Matrix(110 / 72.0, 110 / 72.0)

        for idx in range(max_pages):
            if idx < doc_a.page_count:
                pa = doc_a[idx].get_pixmap(matrix=matrix, alpha=False)
                img_a = Image.frombytes("RGB", (pa.width, pa.height), pa.samples)
            else:
                img_a = None

            if idx < doc_b.page_count:
                pb = doc_b[idx].get_pixmap(matrix=matrix, alpha=False)
                img_b = Image.frombytes("RGB", (pb.width, pb.height), pb.samples)
            else:
                img_b = None

            if img_a is None and img_b is not None:
                img_a = Image.new("RGB", img_b.size, (255, 255, 255))
            elif img_b is None and img_a is not None:
                img_b = Image.new("RGB", img_a.size, (255, 255, 255))

            assert img_a is not None and img_b is not None
            w = max(img_a.size[0], img_b.size[0])
            h = max(img_a.size[1], img_b.size[1])
            if img_a.size != (w, h):
                canvas_a = Image.new("RGB", (w, h), (255, 255, 255))
                canvas_a.paste(img_a, (0, 0))
                img_a = canvas_a
            if img_b.size != (w, h):
                canvas_b = Image.new("RGB", (w, h), (255, 255, 255))
                canvas_b.paste(img_b, (0, 0))
                img_b = canvas_b

            diff = ImageChops.difference(img_a, img_b).convert("L")
            mask = diff.point(lambda v: 255 if v > 18 else 0)
            if mask.getbbox():
                changed_pages += 1

            # Soft background of Document B with bright red overlay on changed pixels
            faded_b = Image.blend(img_b, Image.new("RGB", (w, h), (255, 255, 255)), 0.25)
            red_layer = Image.new("RGB", (w, h), (225, 29, 72))
            highlighted = Image.composite(red_layer, faded_b, mask)

            buf = io.BytesIO()
            highlighted.save(buf, format="JPEG", quality=88, optimize=True)
            pw, ph = w * 72.0 / 110.0, h * 72.0 / 110.0
            new_page = out_doc.new_page(width=pw, height=ph)
            new_page.insert_image(new_page.rect, stream=buf.getvalue())

        out_bytes = out_doc.tobytes(garbage=3, deflate=True)
    finally:
        out_doc.close()
        doc_a.close()
        doc_b.close()

    return ToolResult(
        data=out_bytes,
        filename="pdf_comparison_diff.pdf",
        media_type="application/pdf",
        details={
            "pages_compared": max_pages,
            "pages_with_differences": changed_pages,
        },
    )


def edit_pdf_metadata(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    item = files[0]
    mode = str(opts.get("mode", "set")).lower()

    doc = _open_pdf(item)
    try:
        if mode == "wipe":
            doc.set_metadata({})
        else:
            existing = dict(doc.metadata or {})
            for key in ("title", "author", "subject", "keywords"):
                val = str(opts.get(key, "")).strip()
                if val:
                    existing[key] = val
            doc.set_metadata(existing)
        out_bytes = doc.tobytes(garbage=3, deflate=True)
        pages = doc.page_count
    finally:
        doc.close()

    stem = safe_stem(item.filename)
    return ToolResult(
        data=out_bytes,
        filename=f"{stem}_{'clean_meta' if mode == 'wipe' else 'metadata'}.pdf",
        media_type="application/pdf",
        details={"pages": pages, "mode": mode},
    )


def scan_to_pdf(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    if not files:
        raise ValueError("Upload at least 1 photo or scanned image.")
    style = str(opts.get("style", "crisp_color")).lower()
    page_size = str(opts.get("page_size", "a4")).lower()

    doc = fitz.open()
    try:
        for item in files:
            try:
                pil_img = Image.open(io.BytesIO(item.data))
                pil_img = ImageOps.exif_transpose(pil_img)
                if pil_img.mode != "RGB":
                    pil_img = pil_img.convert("RGB")
            except Exception as exc:
                raise ValueError(f"Could not read '{item.filename}' as an image.") from exc

            if style == "bw_document":
                gray = ImageOps.autocontrast(pil_img.convert("L"), cutoff=2)
                enhanced = ImageEnhance.Contrast(gray).enhance(1.85).convert("RGB")
            elif style == "grayscale":
                gray = ImageOps.autocontrast(pil_img.convert("L"), cutoff=1)
                enhanced = ImageEnhance.Sharpness(gray.convert("RGB")).enhance(1.35)
            else:
                auto = ImageOps.autocontrast(pil_img, cutoff=1)
                enhanced = ImageEnhance.Sharpness(ImageEnhance.Contrast(auto).enhance(1.2)).enhance(1.3)

            buf = io.BytesIO()
            enhanced.save(buf, format="JPEG", quality=88, optimize=True)
            w_px, h_px = enhanced.size
            pw, ph = PAGE_DIMENSIONS_PT.get(page_size, PAGE_DIMENSIONS_PT["a4"])
            if w_px > h_px:
                pw, ph = ph, pw
            page = doc.new_page(width=pw, height=ph)
            margin = 18.0
            scale = min((pw - 2 * margin) / w_px, (ph - 2 * margin) / h_px)
            dw, dh = w_px * scale, h_px * scale
            rect = fitz.Rect((pw - dw) / 2, (ph - dh) / 2, (pw + dw) / 2, (ph + dh) / 2)
            page.insert_image(rect, stream=buf.getvalue())

        out_bytes = doc.tobytes(garbage=3, deflate=True)
    finally:
        doc.close()

    stem = safe_stem(files[0].filename, "scan")
    return ToolResult(
        data=out_bytes,
        filename=f"{stem}_scanned.pdf",
        media_type="application/pdf",
        details={"pages_scanned": len(files), "style": style},
    )
