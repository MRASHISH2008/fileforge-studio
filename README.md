# FileForge Studio

An all-in-one studio for **PDF**, **Image**, **Office & Data**, and **Utility** workflows—inspired by iLovePDF & iLoveIMG, available both as a **standalone Windows desktop app (41 tools)** and a **100% client-side static browser edition (27 tools)**.

## Features

### Desktop / Python Edition (41 Built-In Tools)
- **PDF Suite (22 tools):** Merge PDF, Split & Extract PDF, Remove Pages, Rotate PDF, Organize PDF (reorder/duplicate/reverse/odd-even), Compress PDF, Repair PDF, Crop PDF (auto-trim or fixed margin), Redact PDF (permanent keyword/email/phone redaction), Sign PDF, Flatten & Grayscale PDF, Compare PDFs (visual diff), Edit PDF Metadata, PDF to JPG/PNG, Images to PDF, Scan to PDF, Watermark PDF, Add Page Numbers, Protect PDF (AES-256), Unlock PDF, Extract PDF Text, HTML to PDF.
- **Image Studio (9 tools):** Image Resizer (px, %, presets), Smart Image Enlarger (2×–4× Lanczos + detail sharpening), Compress Image, Format Converter (JPG/PNG/WebP/BMP/TIFF/ICO), Crop/Rotate/Flip, Watermark Image, Strip EXIF Metadata, Photo Collage / Merge, Image Filters & Enhance.
- **Office & Data (8 tools):** Word (`.docx`) to PDF, PDF to Word (`.docx`), Excel (`.xlsx`) to PDF, PDF to Excel (`.xlsx`), PowerPoint (`.pptx`) to PDF, PDF to PowerPoint (`.pptx`), Excel ↔ CSV ↔ JSON, Markdown/Text to PDF.
- **Utilities (2 tools):** Batch ZIP Maker, QR Code Generator.

### Static Browser Edition (`browser-edition/`, 27 Tools)
- Runs 100% inside the browser using `pdf-lib`, `PDF.js`, `JSZip`, `SheetJS`, `QRCode`, and HTML5 `<canvas>` with zero server uploads.
- Configured with `browser-edition/netlify.toml` for static hosting (e.g., Netlify).

## Quick Start (Desktop App / Source)

```powershell
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
.\.venv\Scripts\python.exe launcher.py
```

Or download `FileForgeStudio.exe` from the **Releases** tab to run the standalone Windows desktop app (Edge WebView2 window with Dark/Light mode and native Save As dialog).

## Run Tests

```powershell
.\.venv\Scripts\pytest.exe -v
```
