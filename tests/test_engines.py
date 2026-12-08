"""End-to-end API and engine tests for all FileForge Studio tools."""

from __future__ import annotations

import io
import json
import zipfile

import pymupdf as fitz
import openpyxl
from docx import Document as DocxDocument
from fastapi.testclient import TestClient
from PIL import Image

from app.main import app

client = TestClient(app)


def _make_pdf(pages: list[str]) -> bytes:
    doc = fitz.open()
    for text in pages:
        page = doc.new_page()
        page.insert_text((72, 72), text, fontsize=14)
    data = doc.tobytes()
    doc.close()
    return data


def _make_image(size: tuple[int, int] = (120, 80), fmt: str = "PNG", color=(30, 120, 220)) -> bytes:
    img = Image.new("RGB", size, color=color)
    buf = io.BytesIO()
    img.save(buf, format=fmt)
    return buf.getvalue()


def _make_docx() -> bytes:
    doc = DocxDocument()
    doc.add_heading("Quarterly Report", level=1)
    doc.add_paragraph("Revenue grew cleanly across all regions.")
    tbl = doc.add_table(rows=2, cols=2)
    tbl.cell(0, 0).text = "Region"
    tbl.cell(0, 1).text = "Sales"
    tbl.cell(1, 0).text = "North"
    tbl.cell(1, 1).text = "$120k"
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def _make_xlsx() -> bytes:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Metrics"
    ws.append(["Name", "Score"])
    ws.append(["Alice", 95])
    ws.append(["Bob", 88])
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def test_health_and_catalog():
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"

    tools_res = client.get("/api/tools")
    assert tools_res.status_code == 200
    payload = tools_res.json()
    assert len(payload["tools"]) == 41
    assert set(payload["categories"]) == {"PDF", "Image", "Office & Data", "Utilities"}


def test_pdf_merge_split_remove_rotate():
    pdf1 = _make_pdf(["Page One A", "Page Two A"])
    pdf2 = _make_pdf(["Page One B"])

    # Merge
    res = client.post(
        "/api/process/merge-pdf",
        files=[
            ("files", ("a.pdf", pdf1, "application/pdf")),
            ("files", ("b.pdf", pdf2, "application/pdf")),
        ],
    )
    assert res.status_code == 200
    merged = fitz.open(stream=res.content, filetype="pdf")
    assert merged.page_count == 3
    merged.close()

    # Split all -> ZIP of 3 PDFs
    res_split = client.post(
        "/api/process/split-pdf",
        files=[("files", ("merged.pdf", res.content, "application/pdf"))],
        data={"options": json.dumps({"mode": "all"})},
    )
    assert res_split.status_code == 200
    with zipfile.ZipFile(io.BytesIO(res_split.content)) as zf:
        assert len(zf.namelist()) == 3

    # Extract range
    res_extract = client.post(
        "/api/process/split-pdf",
        files=[("files", ("merged.pdf", res.content, "application/pdf"))],
        data={"options": json.dumps({"mode": "extract", "pages": "1, 3"})},
    )
    assert res_extract.status_code == 200
    extracted = fitz.open(stream=res_extract.content, filetype="pdf")
    assert extracted.page_count == 2
    extracted.close()

    # Remove page 2
    res_remove = client.post(
        "/api/process/remove-pages",
        files=[("files", ("merged.pdf", res.content, "application/pdf"))],
        data={"options": json.dumps({"pages": "2"})},
    )
    assert res_remove.status_code == 200
    trimmed = fitz.open(stream=res_remove.content, filetype="pdf")
    assert trimmed.page_count == 2
    trimmed.close()

    # Rotate
    res_rot = client.post(
        "/api/process/rotate-pdf",
        files=[("files", ("a.pdf", pdf1, "application/pdf"))],
        data={"options": json.dumps({"angle": "90", "pages": "1"})},
    )
    assert res_rot.status_code == 200
    rotated = fitz.open(stream=res_rot.content, filetype="pdf")
    assert rotated[0].rotation == 90
    assert rotated[1].rotation == 0
    rotated.close()


def test_pdf_compress_images_watermark_numbers_security_text():
    img_bytes = _make_image((800, 600), fmt="PNG")

    # Images -> PDF
    res_i2p = client.post(
        "/api/process/jpg-to-pdf",
        files=[
            ("files", ("p1.png", img_bytes, "image/png")),
            ("files", ("p2.png", img_bytes, "image/png")),
        ],
        data={"options": json.dumps({"page_size": "a4", "margin": "small"})},
    )
    assert res_i2p.status_code == 200
    pdf_bytes = res_i2p.content

    # Compress PDF
    res_comp = client.post(
        "/api/process/compress-pdf",
        files=[("files", ("pics.pdf", pdf_bytes, "application/pdf"))],
        data={"options": json.dumps({"level": "high"})},
    )
    assert res_comp.status_code == 200

    # PDF -> JPG (multi-page -> ZIP)
    res_p2j = client.post(
        "/api/process/pdf-to-jpg",
        files=[("files", ("pics.pdf", pdf_bytes, "application/pdf"))],
        data={"options": json.dumps({"format": "jpg", "dpi": "72"})},
    )
    assert res_p2j.status_code == 200
    with zipfile.ZipFile(io.BytesIO(res_p2j.content)) as zf:
        assert len(zf.namelist()) == 2

    # Watermark & Page Numbers
    text_pdf = _make_pdf(["Hello World", "Second Page"])
    res_wm = client.post(
        "/api/process/watermark-pdf",
        files=[("files", ("doc.pdf", text_pdf, "application/pdf"))],
        data={"options": json.dumps({"text": "DRAFT", "opacity": 0.3})},
    )
    assert res_wm.status_code == 200

    res_num = client.post(
        "/api/process/page-numbers",
        files=[("files", ("doc.pdf", res_wm.content, "application/pdf"))],
        data={"options": json.dumps({"position": "bottom-center", "format": "page_x_of_y"})},
    )
    assert res_num.status_code == 200

    # Extract text
    res_txt = client.post(
        "/api/process/extract-pdf-text",
        files=[("files", ("doc.pdf", text_pdf, "application/pdf"))],
        data={"options": json.dumps({"format": "md"})},
    )
    assert res_txt.status_code == 200
    assert "Hello World" in res_txt.text

    # Protect & Unlock
    res_prot = client.post(
        "/api/process/protect-pdf",
        files=[("files", ("doc.pdf", text_pdf, "application/pdf"))],
        data={"options": json.dumps({"password": "secret123"})},
    )
    assert res_prot.status_code == 200
    enc_doc = fitz.open(stream=res_prot.content, filetype="pdf")
    assert enc_doc.needs_pass
    enc_doc.close()

    res_unlock = client.post(
        "/api/process/unlock-pdf",
        files=[("files", ("enc.pdf", res_prot.content, "application/pdf"))],
        data={"options": json.dumps({"password": "secret123"})},
    )
    assert res_unlock.status_code == 200
    dec_doc = fitz.open(stream=res_unlock.content, filetype="pdf")
    assert not dec_doc.needs_pass
    dec_doc.close()


def test_image_studio_tools():
    img = _make_image((200, 100), fmt="PNG")

    # Resize
    res_resize = client.post(
        "/api/process/resize-image",
        files=[("files", ("pic.png", img, "image/png"))],
        data={"options": json.dumps({"mode": "dimensions", "width": 100, "height": 0, "keep_aspect": "true"})},
    )
    assert res_resize.status_code == 200
    out_img = Image.open(io.BytesIO(res_resize.content))
    assert out_img.size == (100, 50)

    # Enlarge 3x
    res_enlarge = client.post(
        "/api/process/enlarge-image",
        files=[("files", ("pic.png", img, "image/png"))],
        data={"options": json.dumps({"scale": "3", "enhance": "crisp"})},
    )
    assert res_enlarge.status_code == 200
    up_img = Image.open(io.BytesIO(res_enlarge.content))
    assert up_img.size == (600, 300)

    # Compress & Convert to WebP
    res_comp = client.post(
        "/api/process/compress-image",
        files=[("files", ("pic.png", img, "image/png"))],
        data={"options": json.dumps({"quality": 65, "format": "webp"})},
    )
    assert res_comp.status_code == 200
    assert Image.open(io.BytesIO(res_comp.content)).format == "WEBP"

    res_conv = client.post(
        "/api/process/convert-image",
        files=[("files", ("pic.png", img, "image/png"))],
        data={"options": json.dumps({"format": "jpg"})},
    )
    assert res_conv.status_code == 200
    assert Image.open(io.BytesIO(res_conv.content)).format == "JPEG"

    # Crop / Rotate / Flip
    res_crop = client.post(
        "/api/process/crop-rotate-image",
        files=[("files", ("pic.png", img, "image/png"))],
        data={"options": json.dumps({"rotate": "90", "flip": "horizontal", "aspect": "1:1"})},
    )
    assert res_crop.status_code == 200
    cropped = Image.open(io.BytesIO(res_crop.content))
    assert cropped.size[0] == cropped.size[1]

    # Watermark & Strip EXIF
    res_wm = client.post(
        "/api/process/watermark-image",
        files=[("files", ("pic.png", img, "image/png"))],
        data={"options": json.dumps({"text": "DEMO", "position": "center"})},
    )
    assert res_wm.status_code == 200

    res_exif = client.post(
        "/api/process/strip-exif",
        files=[("files", ("pic.png", img, "image/png"))],
    )
    assert res_exif.status_code == 200


def test_office_and_utilities():
    # DOCX -> PDF -> DOCX
    docx_bytes = _make_docx()
    res_w2p = client.post(
        "/api/process/word-to-pdf",
        files=[("files", ("report.docx", docx_bytes, "application/vnd.openxmlformats-officedocument.wordprocessingml.document"))],
    )
    assert res_w2p.status_code == 200
    w2p_doc = fitz.open(stream=res_w2p.content, filetype="pdf")
    assert w2p_doc.page_count >= 1
    assert "Quarterly Report" in w2p_doc[0].get_text()
    w2p_doc.close()

    res_p2w = client.post(
        "/api/process/pdf-to-word",
        files=[("files", ("report.pdf", res_w2p.content, "application/pdf"))],
    )
    assert res_p2w.status_code == 200
    parsed_docx = DocxDocument(io.BytesIO(res_p2w.content))
    full_text = "\n".join(p.text for p in parsed_docx.paragraphs)
    assert "Quarterly Report" in full_text

    # XLSX -> PDF & XLSX <-> CSV <-> JSON
    xlsx_bytes = _make_xlsx()
    res_x2p = client.post(
        "/api/process/excel-to-pdf",
        files=[("files", ("metrics.xlsx", xlsx_bytes, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"))],
    )
    assert res_x2p.status_code == 200

    res_json = client.post(
        "/api/process/spreadsheet-convert",
        files=[("files", ("metrics.xlsx", xlsx_bytes, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"))],
        data={"options": json.dumps({"format": "json"})},
    )
    assert res_json.status_code == 200
    records = json.loads(res_json.text)
    assert records[0]["Name"] == "Alice"
    assert str(records[0]["Score"]) == "95"

    res_back_xlsx = client.post(
        "/api/process/spreadsheet-convert",
        files=[("files", ("metrics.json", res_json.content, "application/json"))],
        data={"options": json.dumps({"format": "xlsx"})},
    )
    assert res_back_xlsx.status_code == 200

    # Markdown / Text -> PDF
    res_md = client.post(
        "/api/process/text-to-pdf",
        data={"options": json.dumps({"text": "# Hello\n\n- Item one\n- Item two"})},
    )
    assert res_md.status_code == 200

    # Batch ZIP & QR Code
    res_zip = client.post(
        "/api/process/create-zip",
        files=[
            ("files", ("a.txt", b"hello", "text/plain")),
            ("files", ("b.txt", b"world", "text/plain")),
        ],
        data={"options": json.dumps({"archive_name": "notes"})},
    )
    assert res_zip.status_code == 200
    with zipfile.ZipFile(io.BytesIO(res_zip.content)) as zf:
        assert sorted(zf.namelist()) == ["a.txt", "b.txt"]

    res_qr = client.post(
        "/api/process/qr-generator",
        data={"options": json.dumps({"content": "https://fileforge.local", "box_size": 8})},
    )
    assert res_qr.status_code == 200
    qr_img = Image.open(io.BytesIO(res_qr.content))
    assert qr_img.format == "PNG"


def test_csv_and_validation_errors():
    csv_bytes = b"name,role\nAda,Engineer\nGrace,Scientist\n"
    res_xlsx = client.post(
        "/api/process/spreadsheet-convert",
        files=[("files", ("team.csv", csv_bytes, "text/csv"))],
        data={"options": json.dumps({"format": "xlsx"})},
    )
    assert res_xlsx.status_code == 200

    res_back_csv = client.post(
        "/api/process/spreadsheet-convert",
        files=[("files", ("team.xlsx", res_xlsx.content, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"))],
        data={"options": json.dumps({"format": "csv"})},
    )
    assert res_back_csv.status_code == 200
    assert "Ada,Engineer" in res_back_csv.text

    # Merge requires >= 2 files
    one_pdf = _make_pdf(["Solo"])
    err_merge = client.post(
        "/api/process/merge-pdf",
        files=[("files", ("solo.pdf", one_pdf, "application/pdf"))],
    )
    assert err_merge.status_code == 400

    # Invalid page range
    err_split = client.post(
        "/api/process/split-pdf",
        files=[("files", ("solo.pdf", one_pdf, "application/pdf"))],
        data={"options": json.dumps({"mode": "extract", "pages": "99"})},
    )
    assert err_split.status_code == 400


def test_advanced_ilovepdf_tools():
    pdf_3p = _make_pdf(["Page One", "Secret Token john@example.com", "Page Three"])

    # Organize PDF (reverse + custom)
    res_org = client.post(
        "/api/process/organize-pdf",
        files=[("files", ("doc.pdf", pdf_3p, "application/pdf"))],
        data={"options": json.dumps({"mode": "custom", "order": "3, 1, 3"})},
    )
    assert res_org.status_code == 200
    org_doc = fitz.open(stream=res_org.content, filetype="pdf")
    assert org_doc.page_count == 3
    assert "Page Three" in org_doc[0].get_text()
    assert "Page One" in org_doc[1].get_text()
    org_doc.close()

    # Repair PDF
    res_rep = client.post(
        "/api/process/repair-pdf",
        files=[("files", ("doc.pdf", pdf_3p, "application/pdf"))],
    )
    assert res_rep.status_code == 200

    # Crop PDF (auto & margin)
    res_crop = client.post(
        "/api/process/crop-pdf",
        files=[("files", ("doc.pdf", pdf_3p, "application/pdf"))],
        data={"options": json.dumps({"mode": "margin", "margin_percent": 5})},
    )
    assert res_crop.status_code == 200

    # Redact PDF (keywords + emails)
    res_red = client.post(
        "/api/process/redact-pdf",
        files=[("files", ("doc.pdf", pdf_3p, "application/pdf"))],
        data={"options": json.dumps({"keywords": "Secret Token", "preset": "emails"})},
    )
    assert res_red.status_code == 200
    red_doc = fitz.open(stream=res_red.content, filetype="pdf")
    page2_text = red_doc[1].get_text()
    assert "Secret Token" not in page2_text
    assert "john@example.com" not in page2_text
    red_doc.close()

    # Sign PDF
    res_sign = client.post(
        "/api/process/sign-pdf",
        files=[("files", ("doc.pdf", pdf_3p, "application/pdf"))],
        data={"options": json.dumps({"signer": "Alice Founder", "target_pages": "last"})},
    )
    assert res_sign.status_code == 200
    sign_doc = fitz.open(stream=res_sign.content, filetype="pdf")
    assert "Alice Founder" in sign_doc[2].get_text()
    sign_doc.close()

    # Flatten & Grayscale PDF
    res_flat = client.post(
        "/api/process/flatten-pdf",
        files=[("files", ("doc.pdf", pdf_3p, "application/pdf"))],
        data={"options": json.dumps({"mode": "grayscale", "dpi": 100})},
    )
    assert res_flat.status_code == 200

    # Compare PDFs
    pdf_b = _make_pdf(["Page One", "Modified Line", "Page Three"])
    res_cmp = client.post(
        "/api/process/compare-pdf",
        files=[
            ("files", ("a.pdf", pdf_3p, "application/pdf")),
            ("files", ("b.pdf", pdf_b, "application/pdf")),
        ],
    )
    assert res_cmp.status_code == 200
    cmp_details = json.loads(res_cmp.headers["X-FileForge-Details"])
    assert cmp_details["pages_with_differences"] >= 1

    # Edit PDF Metadata (set & wipe)
    res_meta = client.post(
        "/api/process/pdf-metadata",
        files=[("files", ("doc.pdf", pdf_3p, "application/pdf"))],
        data={"options": json.dumps({"mode": "set", "title": "Annual Report", "author": "FileForge"})},
    )
    assert res_meta.status_code == 200
    m_doc = fitz.open(stream=res_meta.content, filetype="pdf")
    assert m_doc.metadata["title"] == "Annual Report"
    m_doc.close()

    # Scan to PDF
    photo = _make_image((300, 400), fmt="JPEG")
    res_scan = client.post(
        "/api/process/scan-to-pdf",
        files=[("files", ("receipt.jpg", photo, "image/jpeg"))],
        data={"options": json.dumps({"style": "bw_document", "page_size": "a4"})},
    )
    assert res_scan.status_code == 200

    # HTML to PDF
    res_html = client.post(
        "/api/process/html-to-pdf",
        data={"options": json.dumps({"html": "<h1>Hello HTML</h1><p>Paragraph text</p><li>Bullet</li>"})},
    )
    assert res_html.status_code == 200
    html_details = json.loads(res_html.headers["X-FileForge-Details"])
    assert html_details["blocks_rendered"] == 3
    h_doc = fitz.open(stream=res_html.content, filetype="pdf")
    assert "Hello HTML" in h_doc[0].get_text()
    h_doc.close()


def test_ppt_excel_and_extra_image_tools():
    # Excel PDF -> PDF to Excel (.xlsx)
    xlsx_bytes = _make_xlsx()
    res_x2p = client.post(
        "/api/process/excel-to-pdf",
        files=[("files", ("metrics.xlsx", xlsx_bytes, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"))],
    )
    assert res_x2p.status_code == 200

    res_p2x = client.post(
        "/api/process/pdf-to-excel",
        files=[("files", ("metrics.pdf", res_x2p.content, "application/pdf"))],
    )
    assert res_p2x.status_code == 200
    wb = openpyxl.load_workbook(io.BytesIO(res_p2x.content))
    assert len(wb.sheetnames) >= 1

    # PDF -> PowerPoint (.pptx) -> PDF
    pdf_2p = _make_pdf(["Slide One Title", "Slide Two Body"])
    res_p2ppt = client.post(
        "/api/process/pdf-to-ppt",
        files=[("files", ("deck.pdf", pdf_2p, "application/pdf"))],
        data={"options": json.dumps({"dpi": "96"})},
    )
    assert res_p2ppt.status_code == 200

    from pptx import Presentation

    prs = Presentation(io.BytesIO(res_p2ppt.content))
    assert len(prs.slides) == 2

    # Build text-based PPTX -> PDF
    text_prs = Presentation()
    s1 = text_prs.slides.add_slide(text_prs.slide_layouts[1])
    s1.shapes.title.text = "Quarterly Deck"
    s1.placeholders[1].text = "Key Highlights"
    ppt_buf = io.BytesIO()
    text_prs.save(ppt_buf)

    res_ppt2pdf = client.post(
        "/api/process/ppt-to-pdf",
        files=[("files", ("deck.pptx", ppt_buf.getvalue(), "application/vnd.openxmlformats-officedocument.presentationml.presentation"))],
    )
    assert res_ppt2pdf.status_code == 200
    ppt_pdf = fitz.open(stream=res_ppt2pdf.content, filetype="pdf")
    assert "Quarterly Deck" in ppt_pdf[0].get_text()
    ppt_pdf.close()

    # Photo Collage / Merge Images & Image Filters
    im1 = _make_image((120, 80), fmt="PNG", color=(200, 40, 40))
    im2 = _make_image((120, 80), fmt="PNG", color=(40, 200, 40))
    res_collage = client.post(
        "/api/process/merge-images",
        files=[
            ("files", ("a.png", im1, "image/png")),
            ("files", ("b.png", im2, "image/png")),
        ],
        data={"options": json.dumps({"layout": "horizontal", "gap": 10, "format": "png"})},
    )
    assert res_collage.status_code == 200
    c_img = Image.open(io.BytesIO(res_collage.content))
    assert c_img.size == (250, 80)

    res_filter = client.post(
        "/api/process/filter-image",
        files=[("files", ("a.png", im1, "image/png"))],
        data={"options": json.dumps({"effect": "sepia"})},
    )
    assert res_filter.status_code == 200
