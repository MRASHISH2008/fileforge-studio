"""Image processing engine powered by Pillow (resize, smart enlarge, compress, convert, edit)."""

from __future__ import annotations

import io
from pathlib import Path
from typing import Any, Callable

from PIL import Image, ImageColor, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

from .common import ToolResult, UploadedItem, bundle_zip, safe_stem

EXT_TO_PIL_FORMAT: dict[str, str] = {
    "jpg": "JPEG",
    "jpeg": "JPEG",
    "png": "PNG",
    "webp": "WEBP",
    "bmp": "BMP",
    "tiff": "TIFF",
    "ico": "ICO",
}

EXT_TO_MEDIA_TYPE: dict[str, str] = {
    "jpg": "image/jpeg",
    "png": "image/png",
    "webp": "image/webp",
    "bmp": "image/bmp",
    "tiff": "image/tiff",
    "ico": "image/x-icon",
}

PRESET_SIZES: dict[str, tuple[int, int]] = {
    "hd_1080p": (1920, 1080),
    "square_1080": (1080, 1080),
    "story_1080x1920": (1080, 1920),
    "thumbnail_640": (640, 360),
}


def _open_image(item: UploadedItem) -> tuple[Image.Image, str]:
    try:
        img = Image.open(io.BytesIO(item.data))
        fmt = (img.format or Path(item.filename).suffix.lstrip(".") or "PNG").upper()
        img = ImageOps.exif_transpose(img)
        return img, fmt
    except Exception as exc:
        raise ValueError(f"Could not read '{item.filename}' as an image.") from exc


def _prepare_for_format(img: Image.Image, target_ext: str) -> Image.Image:
    ext = target_ext.lower()
    if ext in ("jpg", "jpeg", "bmp"):
        if img.mode in ("RGBA", "LA", "P"):
            bg = Image.new("RGB", img.size, (255, 255, 255))
            rgba = img.convert("RGBA")
            bg.paste(rgba, mask=rgba.split()[3])
            return bg
        if img.mode != "RGB":
            return img.convert("RGB")
    elif ext == "ico":
        if img.mode != "RGBA":
            img = img.convert("RGBA")
        if max(img.size) > 256:
            img = img.copy()
            img.thumbnail((256, 256), Image.Resampling.LANCZOS)
    elif img.mode == "P":
        return img.convert("RGBA")
    return img


def _encode_image(img: Image.Image, target_ext: str, quality: int = 88) -> bytes:
    ext = "jpg" if target_ext.lower() in ("jpg", "jpeg") else target_ext.lower()
    pil_fmt = EXT_TO_PIL_FORMAT.get(ext, "PNG")
    prepared = _prepare_for_format(img, ext)
    buf = io.BytesIO()
    save_kwargs: dict[str, Any] = {}
    if pil_fmt in ("JPEG", "WEBP"):
        save_kwargs["quality"] = max(10, min(98, quality))
        save_kwargs["optimize"] = True
    elif pil_fmt == "PNG":
        save_kwargs["optimize"] = True
    prepared.save(buf, format=pil_fmt, **save_kwargs)
    return buf.getvalue()


def _source_ext(pil_fmt: str) -> str:
    fmt = pil_fmt.upper()
    if fmt == "JPEG":
        return "jpg"
    ext = fmt.lower()
    return ext if ext in EXT_TO_MEDIA_TYPE else "png"


def _run_batch(
    files: list[UploadedItem],
    suffix: str,
    worker: Callable[[Image.Image, str], tuple[Image.Image, str, int, dict[str, Any]]],
    zip_name: str,
) -> ToolResult:
    if not files:
        raise ValueError("Upload at least 1 image file.")

    outputs: list[tuple[str, bytes, str]] = []
    total_in = sum(len(f.data) for f in files)
    total_out = 0
    extra_summary: dict[str, Any] = {}

    for item in files:
        img, orig_fmt = _open_image(item)
        transformed, out_ext, quality, info = worker(img, orig_fmt)
        out_bytes = _encode_image(transformed, out_ext, quality=quality)
        total_out += len(out_bytes)
        out_name = f"{safe_stem(item.filename)}_{suffix}.{out_ext}"
        outputs.append((out_name, out_bytes, EXT_TO_MEDIA_TYPE.get(out_ext, "application/octet-stream")))
        extra_summary = info

    saved_pct = round((1 - total_out / total_in) * 100, 1) if total_in else 0.0
    details = {
        "files_processed": len(outputs),
        "input_bytes": total_in,
        "output_bytes": total_out,
        "saved_percent": saved_pct,
        **extra_summary,
    }

    if len(outputs) == 1:
        name, data, media_type = outputs[0]
        return ToolResult(data=data, filename=name, media_type=media_type, details=details)

    zip_bytes = bundle_zip([(name, data) for name, data, _ in outputs])
    return ToolResult(
        data=zip_bytes,
        filename=zip_name,
        media_type="application/zip",
        details=details,
    )


def resize_images(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    mode = str(opts.get("mode", "dimensions")).lower()
    width_opt = int(opts.get("width", 1200) or 0)
    height_opt = int(opts.get("height", 0) or 0)
    percent = max(5, min(500, int(opts.get("percent", 50))))
    keep_aspect = str(opts.get("keep_aspect", "true")).lower() in ("true", "1", "yes")
    preset = str(opts.get("preset", "hd_1080p")).lower()

    def transform(img: Image.Image, orig_fmt: str) -> tuple[Image.Image, str, int, dict[str, Any]]:
        w, h = img.size
        if mode == "percentage":
            new_w = max(1, round(w * percent / 100.0))
            new_h = max(1, round(h * percent / 100.0))
        elif mode == "preset":
            target_w, target_h = PRESET_SIZES.get(preset, (1920, 1080))
            if keep_aspect:
                scale = min(target_w / w, target_h / h)
                new_w = max(1, round(w * scale))
                new_h = max(1, round(h * scale))
            else:
                new_w, new_h = target_w, target_h
        else:
            if width_opt <= 0 and height_opt <= 0:
                raise ValueError("Provide a target width or height in pixels.")
            if keep_aspect:
                if width_opt > 0 and height_opt > 0:
                    scale = min(width_opt / w, height_opt / h)
                    new_w = max(1, round(w * scale))
                    new_h = max(1, round(h * scale))
                elif width_opt > 0:
                    new_w = width_opt
                    new_h = max(1, round(h * (width_opt / w)))
                else:
                    new_h = height_opt
                    new_w = max(1, round(w * (height_opt / h)))
            else:
                new_w = width_opt if width_opt > 0 else w
                new_h = height_opt if height_opt > 0 else h

        if max(new_w, new_h) > 12000:
            raise ValueError("Target image dimensions exceed the 12,000 px safety limit.")

        resized = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
        return resized, _source_ext(orig_fmt), 90, {"last_dimensions": f"{new_w}x{new_h}"}

    return _run_batch(files, "resized", transform, "resized_images.zip")


def enlarge_images(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    scale = max(2, min(4, int(opts.get("scale", 2))))
    sharpness = str(opts.get("enhance", "medium")).lower()
    sharp_config = {
        "subtle": (1.2, 90, 3),
        "medium": (1.6, 130, 2),
        "crisp": (2.0, 175, 2),
    }.get(sharpness, (1.6, 130, 2))

    def transform(img: Image.Image, orig_fmt: str) -> tuple[Image.Image, str, int, dict[str, Any]]:
        w, h = img.size
        new_w, new_h = w * scale, h * scale
        if max(new_w, new_h) > 12000:
            raise ValueError(
                f"Upscaling {w}x{h} by {scale}x exceeds the 12,000 px output limit."
            )

        up = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
        radius, pct, thresh = sharp_config
        if up.mode in ("RGB", "RGBA"):
            up = up.filter(ImageFilter.UnsharpMask(radius=radius, percent=pct, threshold=thresh))
            up = ImageEnhance.Sharpness(up).enhance(1.12)
        return (
            up,
            _source_ext(orig_fmt),
            93,
            {"scale": f"{scale}x", "last_dimensions": f"{new_w}x{new_h}"},
        )

    return _run_batch(files, f"upscaled_{scale}x", transform, f"upscaled_{scale}x_images.zip")


def compress_images(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    quality = max(15, min(95, int(opts.get("quality", 72))))
    target_format = str(opts.get("format", "keep")).lower()

    def transform(img: Image.Image, orig_fmt: str) -> tuple[Image.Image, str, int, dict[str, Any]]:
        out_ext = _source_ext(orig_fmt) if target_format == "keep" else target_format
        if out_ext == "png":
            # Quantize softly only when compressing PNGs noticeably
            quant = img.convert("RGBA").quantize(colors=256, method=Image.Quantize.FASTOCTREE)
            return quant, "png", quality, {"quality": quality}
        return img, out_ext, quality, {"quality": quality}

    return _run_batch(files, "compressed", transform, "compressed_images.zip")


def convert_images(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    target = str(opts.get("format", "webp")).lower()
    if target == "jpeg":
        target = "jpg"
    if target not in EXT_TO_MEDIA_TYPE:
        raise ValueError(f"Unsupported output image format '{target}'.")
    quality = max(20, min(98, int(opts.get("quality", 90))))

    def transform(img: Image.Image, _orig_fmt: str) -> tuple[Image.Image, str, int, dict[str, Any]]:
        return img, target, quality, {"target_format": target.upper()}

    return _run_batch(files, f"to_{target}", transform, f"converted_to_{target}.zip")


def crop_rotate_images(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    rotate_deg = int(opts.get("rotate", 0))
    flip = str(opts.get("flip", "none")).lower()
    aspect = str(opts.get("aspect", "none")).lower()

    aspect_ratios: dict[str, tuple[int, int]] = {
        "1:1": (1, 1),
        "16:9": (16, 9),
        "4:3": (4, 3),
        "4:5": (4, 5),
        "9:16": (9, 16),
    }

    def transform(img: Image.Image, orig_fmt: str) -> tuple[Image.Image, str, int, dict[str, Any]]:
        out = img.copy()
        if rotate_deg in (90, 180, 270):
            # Pillow rotate is counter-clockwise; negate for intuitive clockwise degrees
            out = out.rotate(-rotate_deg, expand=True)
        if flip == "horizontal":
            out = ImageOps.mirror(out)
        elif flip == "vertical":
            out = ImageOps.flip(out)

        if aspect in aspect_ratios:
            rw, rh = aspect_ratios[aspect]
            w, h = out.size
            target_ratio = rw / rh
            current_ratio = w / h
            if current_ratio > target_ratio:
                crop_w = max(1, round(h * target_ratio))
                left = (w - crop_w) // 2
                out = out.crop((left, 0, left + crop_w, h))
            elif current_ratio < target_ratio:
                crop_h = max(1, round(w / target_ratio))
                top = (h - crop_h) // 2
                out = out.crop((0, top, w, top + crop_h))

        return (
            out,
            _source_ext(orig_fmt),
            90,
            {"last_dimensions": f"{out.size[0]}x{out.size[1]}"},
        )

    return _run_batch(files, "edited", transform, "edited_images.zip")


def watermark_images(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    text = str(opts.get("text", "© FileForge")).strip()
    if not text:
        raise ValueError("Watermark text cannot be empty.")
    position = str(opts.get("position", "bottom-right")).lower()
    opacity = max(15, min(255, round(float(opts.get("opacity", 0.55)) * 255)))

    def transform(img: Image.Image, orig_fmt: str) -> tuple[Image.Image, str, int, dict[str, Any]]:
        base = img.convert("RGBA")
        overlay = Image.new("RGBA", base.size, (255, 255, 255, 0))
        draw = ImageDraw.Draw(overlay)
        font_size = max(16, min(96, round(min(base.size) * 0.045)))
        try:
            font = ImageFont.truetype("arial.ttf", font_size)
        except Exception:
            font = ImageFont.load_default(size=font_size)

        bbox = draw.textbbox((0, 0), text, font=font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        pad = max(16, round(font_size * 0.6))
        w, h = base.size

        coords = {
            "top-left": (pad, pad),
            "top-right": (max(pad, w - tw - pad), pad),
            "bottom-left": (pad, max(pad, h - th - pad)),
            "bottom-right": (max(pad, w - tw - pad), max(pad, h - th - pad)),
            "center": ((w - tw) // 2, (h - th) // 2),
        }
        x, y = coords.get(position, coords["bottom-right"])

        # Subtle dark backing shadow + crisp light text for legibility on any photo
        draw.text((x + 1, y + 1), text, font=font, fill=(0, 0, 0, opacity))
        draw.text((x, y), text, font=font, fill=(255, 255, 255, opacity))
        combined = Image.alpha_composite(base, overlay)
        return combined, _source_ext(orig_fmt), 90, {"position": position}

    return _run_batch(files, "watermarked", transform, "watermarked_images.zip")


def strip_exif_images(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    def transform(img: Image.Image, orig_fmt: str) -> tuple[Image.Image, str, int, dict[str, Any]]:
        clean = Image.frombytes(img.mode, img.size, img.tobytes())
        return clean, _source_ext(orig_fmt), 92, {"metadata_stripped": True}

    return _run_batch(files, "clean", transform, "clean_images.zip")


def merge_images(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    if len(files) < 2:
        raise ValueError("Upload at least 2 images to merge into a collage or strip.")
    layout = str(opts.get("layout", "vertical")).lower()
    gap = max(0, min(80, int(opts.get("gap", 12))))
    out_format = str(opts.get("format", "png")).lower()
    if out_format not in ("png", "jpg", "webp"):
        out_format = "png"
    try:
        bg_rgb = ImageColor.getrgb(str(opts.get("bg_color", "#FFFFFF")).strip() or "#FFFFFF")
    except ValueError:
        bg_rgb = (255, 255, 255)

    opened: list[Image.Image] = []
    for item in files:
        img, _ = _open_image(item)
        opened.append(img.convert("RGB"))

    if layout == "horizontal":
        target_h = min(max(im.size[1] for im in opened), 1600)
        resized = [
            im.resize((max(1, round(im.size[0] * target_h / im.size[1])), target_h), Image.Resampling.LANCZOS)
            for im in opened
        ]
        total_w = sum(im.size[0] for im in resized) + gap * (len(resized) - 1)
        canvas = Image.new("RGB", (total_w, target_h), bg_rgb)
        x = 0
        for im in resized:
            canvas.paste(im, (x, 0))
            x += im.size[0] + gap
    elif layout == "grid_2col":
        target_w = min(max(im.size[0] for im in opened), 1000)
        resized = [
            im.resize((target_w, max(1, round(im.size[1] * target_w / im.size[0]))), Image.Resampling.LANCZOS)
            for im in opened
        ]
        rows_count = (len(resized) + 1) // 2
        row_heights: list[int] = []
        for r in range(rows_count):
            pair = resized[r * 2 : r * 2 + 2]
            row_heights.append(max(im.size[1] for im in pair))
        total_w = target_w * 2 + gap
        total_h = sum(row_heights) + gap * max(0, rows_count - 1)
        canvas = Image.new("RGB", (total_w, total_h), bg_rgb)
        y = 0
        for r in range(rows_count):
            pair = resized[r * 2 : r * 2 + 2]
            for c, im in enumerate(pair):
                canvas.paste(im, (c * (target_w + gap), y))
            y += row_heights[r] + gap
    else:
        target_w = min(max(im.size[0] for im in opened), 1600)
        resized = [
            im.resize((target_w, max(1, round(im.size[1] * target_w / im.size[0]))), Image.Resampling.LANCZOS)
            for im in opened
        ]
        total_h = sum(im.size[1] for im in resized) + gap * (len(resized) - 1)
        canvas = Image.new("RGB", (target_w, total_h), bg_rgb)
        y = 0
        for im in resized:
            canvas.paste(im, (0, y))
            y += im.size[1] + gap

    out_bytes = _encode_image(canvas, out_format, quality=92)
    stem = safe_stem(files[0].filename, "collage")
    return ToolResult(
        data=out_bytes,
        filename=f"{stem}_{layout}.{out_format}",
        media_type=EXT_TO_MEDIA_TYPE.get(out_format, "image/png"),
        details={"images_merged": len(files), "dimensions": f"{canvas.size[0]}x{canvas.size[1]}"},
    )


def filter_images(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    effect = str(opts.get("effect", "grayscale")).lower()

    def transform(img: Image.Image, orig_fmt: str) -> tuple[Image.Image, str, int, dict[str, Any]]:
        rgb = img.convert("RGB")
        if effect == "grayscale":
            out = ImageOps.grayscale(rgb).convert("RGB")
        elif effect == "sepia":
            gray = ImageOps.grayscale(rgb)
            out = ImageOps.colorize(gray, black="#2E1C0B", white="#F6E6C9")
        elif effect == "autocontrast":
            out = ImageOps.autocontrast(rgb, cutoff=1)
        elif effect == "sharpen":
            out = ImageEnhance.Sharpness(rgb).enhance(2.0)
        elif effect == "blur":
            out = rgb.filter(ImageFilter.GaussianBlur(radius=3.5))
        elif effect == "brighten":
            out = ImageEnhance.Brightness(rgb).enhance(1.25)
        elif effect == "invert":
            out = ImageOps.invert(rgb)
        else:
            out = rgb
        return out, _source_ext(orig_fmt), 90, {"effect": effect}

    return _run_batch(files, effect, transform, f"{effect}_images.zip")
