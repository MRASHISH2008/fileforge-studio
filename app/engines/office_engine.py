"""Office, spreadsheet, and document conversion engine (Word, Excel, CSV, JSON, Markdown, PDF)."""

from __future__ import annotations

import csv
import io
import json
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

import pymupdf as fitz
import openpyxl
from docx import Document as DocxDocument
from openpyxl.styles import Font as XlFont, PatternFill
from pptx import Presentation
from pptx.util import Inches
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from .common import ToolResult, UploadedItem, bundle_zip, safe_stem


def _build_pdf_styles():
    base = getSampleStyleSheet()
    styles = {
        "h1": ParagraphStyle(
            "FFH1",
            parent=base["Heading1"],
            fontSize=18,
            leading=22,
            spaceAfter=8,
            textColor=colors.HexColor("#111827"),
        ),
        "h2": ParagraphStyle(
            "FFH2",
            parent=base["Heading2"],
            fontSize=14,
            leading=18,
            spaceBefore=8,
            spaceAfter=6,
            textColor=colors.HexColor("#1F2937"),
        ),
        "h3": ParagraphStyle(
            "FFH3",
            parent=base["Heading3"],
            fontSize=11.5,
            leading=15,
            spaceBefore=6,
            spaceAfter=4,
            textColor=colors.HexColor("#374151"),
        ),
        "body": ParagraphStyle(
            "FFBody",
            parent=base["Normal"],
            fontSize=10.5,
            leading=14.5,
            spaceAfter=6,
            textColor=colors.HexColor("#1F2937"),
        ),
        "cell": ParagraphStyle(
            "FFCell",
            parent=base["Normal"],
            fontSize=8.5,
            leading=11,
            textColor=colors.HexColor("#111827"),
        ),
        "cell_hdr": ParagraphStyle(
            "FFCellHdr",
            parent=base["Normal"],
            fontSize=8.5,
            leading=11,
            textColor=colors.white,
        ),
    }
    return styles


def _runs_to_markup(paragraph) -> str:
    parts: list[str] = []
    for run in paragraph.runs:
        txt = escape(run.text or "")
        if not txt:
            continue
        if run.bold:
            txt = f"<b>{txt}</b>"
        if run.italic:
            txt = f"<i>{txt}</i>"
        parts.append(txt)
    markup = "".join(parts).strip()
    return markup if markup else escape(paragraph.text or "")


def docx_to_pdf(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    item = files[0]
    try:
        doc = DocxDocument(io.BytesIO(item.data))
    except Exception as exc:
        raise ValueError(f"Could not read '{item.filename}' as a .docx Word document.") from exc

    styles = _build_pdf_styles()
    story: list[Any] = []

    for p in doc.paragraphs:
        text = p.text.strip()
        if not text:
            story.append(Spacer(1, 5))
            continue
        style_name = (p.style.name or "").lower() if p.style else ""
        markup = _runs_to_markup(p)
        if "heading 1" in style_name or style_name == "title":
            story.append(Paragraph(markup, styles["h1"]))
        elif "heading 2" in style_name or style_name == "subtitle":
            story.append(Paragraph(markup, styles["h2"]))
        elif "heading" in style_name:
            story.append(Paragraph(markup, styles["h3"]))
        elif "list" in style_name:
            story.append(Paragraph(f"&bull; {markup}", styles["body"]))
        else:
            story.append(Paragraph(markup, styles["body"]))

    for tbl in doc.tables:
        rows_data: list[list[Paragraph]] = []
        for r_idx, row in enumerate(tbl.rows):
            row_cells: list[Paragraph] = []
            for cell in row.cells:
                cell_style = styles["cell_hdr"] if r_idx == 0 else styles["cell"]
                cell_txt = escape(cell.text.strip() or " ")
                if r_idx == 0:
                    cell_txt = f"<b>{cell_txt}</b>"
                row_cells.append(Paragraph(cell_txt, cell_style))
            rows_data.append(row_cells)
        if rows_data:
            col_count = max(len(r) for r in rows_data)
            avail_w = A4[0] - 36 * mm
            col_w = avail_w / max(1, col_count)
            rl_table = Table(rows_data, colWidths=[col_w] * col_count, repeatRows=1)
            rl_table.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E293B")),
                        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                        ("VALIGN", (0, 0), (-1, -1), "TOP"),
                        ("TOPPADDING", (0, 0), (-1, -1), 5),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                        ("LEFTPADDING", (0, 0), (-1, -1), 6),
                        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                    ]
                )
            )
            story.append(Spacer(1, 6))
            story.append(rl_table)
            story.append(Spacer(1, 10))

    if not story:
        story.append(Paragraph("(Empty document)", styles["body"]))

    out_buf = io.BytesIO()
    pdf_doc = SimpleDocTemplate(
        out_buf,
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
    )
    pdf_doc.build(story)
    out_bytes = out_buf.getvalue()

    stem = safe_stem(item.filename)
    return ToolResult(
        data=out_bytes,
        filename=f"{stem}.pdf",
        media_type="application/pdf",
        details={
            "paragraphs": len(doc.paragraphs),
            "tables": len(doc.tables),
            "output_bytes": len(out_bytes),
        },
    )


def pdf_to_docx(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    item = files[0]
    try:
        pdf_doc = fitz.open(stream=item.data, filetype="pdf")
    except Exception as exc:
        raise ValueError(f"Could not open '{item.filename}' as a valid PDF.") from exc

    if pdf_doc.needs_pass:
        pdf_doc.close()
        raise ValueError("PDF is password-protected. Unlock it first with Unlock PDF.")

    docx = DocxDocument()
    paragraphs_written = 0
    try:
        page_count = pdf_doc.page_count
        for page_idx, page in enumerate(pdf_doc):
            if page_idx > 0:
                docx.add_page_break()
            data = page.get_text("dict")
            for block in data.get("blocks", []):
                if block.get("type") != 0:
                    continue
                lines_text: list[str] = []
                max_font = 0.0
                is_bold = False
                for line in block.get("lines", []):
                    span_parts: list[str] = []
                    for span in line.get("spans", []):
                        txt = span.get("text", "")
                        if txt:
                            span_parts.append(txt)
                            max_font = max(max_font, float(span.get("size", 0.0)))
                            if span.get("flags", 0) & 16:
                                is_bold = True
                    joined = "".join(span_parts).strip()
                    if joined:
                        lines_text.append(joined)

                block_text = " ".join(lines_text).strip()
                if not block_text:
                    continue

                if max_font >= 17.5:
                    docx.add_heading(block_text, level=1)
                elif max_font >= 13.5 and len(block_text) < 120:
                    docx.add_heading(block_text, level=2)
                else:
                    p = docx.add_paragraph()
                    run = p.add_run(block_text)
                    run.bold = is_bold
                paragraphs_written += 1
    finally:
        pdf_doc.close()

    out_buf = io.BytesIO()
    docx.save(out_buf)
    out_bytes = out_buf.getvalue()
    stem = safe_stem(item.filename)
    return ToolResult(
        data=out_bytes,
        filename=f"{stem}.docx",
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        details={"pages_processed": page_count, "paragraphs_written": paragraphs_written},
    )


def xlsx_to_pdf(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    item = files[0]
    try:
        wb = openpyxl.load_workbook(io.BytesIO(item.data), data_only=True)
    except Exception as exc:
        raise ValueError(f"Could not read '{item.filename}' as an .xlsx Excel file.") from exc

    styles = _build_pdf_styles()
    story: list[Any] = []
    max_cols_seen = 1

    for idx, sheet_name in enumerate(wb.sheetnames):
        ws = wb[sheet_name]
        rows = list(ws.iter_rows(values_only=True))
        # Trim trailing completely empty rows
        while rows and all(v is None or str(v).strip() == "" for v in rows[-1]):
            rows.pop()
        if not rows:
            continue

        max_cols = max(len(r) for r in rows)
        max_cols_seen = max(max_cols_seen, max_cols)
        if idx > 0 and story:
            story.append(PageBreak())
        story.append(Paragraph(escape(sheet_name), styles["h2"]))

        table_rows: list[list[Paragraph]] = []
        for r_idx, row in enumerate(rows):
            c_style = styles["cell_hdr"] if r_idx == 0 else styles["cell"]
            row_cells: list[Paragraph] = []
            for col_i in range(max_cols):
                val = row[col_i] if col_i < len(row) else ""
                txt = escape("" if val is None else str(val))
                if r_idx == 0:
                    txt = f"<b>{txt or ' '}</b>"
                row_cells.append(Paragraph(txt or " ", c_style))
            table_rows.append(row_cells)

        page_size = landscape(A4) if max_cols > 5 else A4
        avail_w = page_size[0] - 28 * mm
        col_w = avail_w / max(1, max_cols)
        tbl = Table(table_rows, colWidths=[col_w] * max_cols, repeatRows=1)
        tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F172A")),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
                    ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                    ("LEFTPADDING", (0, 0), (-1, -1), 5),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        story.append(tbl)

    if not story:
        story.append(Paragraph("(Empty workbook)", styles["body"]))

    final_page_size = landscape(A4) if max_cols_seen > 5 else A4
    out_buf = io.BytesIO()
    pdf_doc = SimpleDocTemplate(
        out_buf,
        pagesize=final_page_size,
        leftMargin=14 * mm,
        rightMargin=14 * mm,
        topMargin=14 * mm,
        bottomMargin=14 * mm,
    )
    pdf_doc.build(story)
    out_bytes = out_buf.getvalue()

    stem = safe_stem(item.filename)
    return ToolResult(
        data=out_bytes,
        filename=f"{stem}.pdf",
        media_type="application/pdf",
        details={"sheets": len(wb.sheetnames), "output_bytes": len(out_bytes)},
    )


def _rows_to_xlsx(sheets: dict[str, list[list[Any]]]) -> bytes:
    wb = openpyxl.Workbook()
    first = True
    header_fill = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid")
    header_font = XlFont(bold=True, color="FFFFFF")

    for sheet_name, rows in sheets.items():
        ws = wb.active if first else wb.create_sheet()
        first = False
        ws.title = sheet_name[:31] or "Sheet1"
        for r_idx, row in enumerate(rows, start=1):
            ws.append(row)
            if r_idx == 1:
                for col_idx in range(1, len(row) + 1):
                    cell = ws.cell(row=1, column=col_idx)
                    cell.fill = header_fill
                    cell.font = header_font
        ws.freeze_panes = "A2"
        for col in ws.columns:
            max_len = max((len(str(c.value or "")) for c in col), default=8)
            ws.column_dimensions[col[0].column_letter].width = min(45, max(10, max_len + 3))

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def spreadsheet_convert(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    item = files[0]
    target = str(opts.get("format", "csv")).lower()
    if target not in ("csv", "json", "xlsx"):
        raise ValueError("Target format must be csv, json, or xlsx.")

    src_ext = Path(item.filename).suffix.lower().lstrip(".")
    stem = safe_stem(item.filename)

    # 1. Load source into normalized dict[sheet_name, list[list[Any]]]
    sheets: dict[str, list[list[Any]]] = {}
    if src_ext == "xlsx":
        try:
            wb = openpyxl.load_workbook(io.BytesIO(item.data), data_only=True)
        except Exception as exc:
            raise ValueError(f"Could not read '{item.filename}' as an Excel (.xlsx) file.") from exc
        for name in wb.sheetnames:
            ws = wb[name]
            rows = [list(r) for r in ws.iter_rows(values_only=True)]
            while rows and all(v is None or str(v).strip() == "" for v in rows[-1]):
                rows.pop()
            sheets[name] = rows
    elif src_ext == "csv":
        text = item.data.decode("utf-8-sig", errors="replace")
        reader = csv.reader(io.StringIO(text))
        sheets["Sheet1"] = [row for row in reader]
    elif src_ext == "json":
        try:
            parsed = json.loads(item.data.decode("utf-8-sig"))
        except Exception as exc:
            raise ValueError(f"Could not parse '{item.filename}' as valid JSON.") from exc
        if isinstance(parsed, list):
            if parsed and isinstance(parsed[0], dict):
                headers: list[str] = []
                for obj in parsed:
                    if isinstance(obj, dict):
                        for k in obj.keys():
                            if str(k) not in headers:
                                headers.append(str(k))
                rows: list[list[Any]] = [headers]
                for obj in parsed:
                    if isinstance(obj, dict):
                        rows.append([obj.get(h, "") for h in headers])
                sheets["Sheet1"] = rows
            else:
                sheets["Sheet1"] = [[v] if not isinstance(v, list) else v for v in parsed]
        elif isinstance(parsed, dict):
            # Map of sheet -> rows OR single object
            if all(isinstance(v, list) for v in parsed.values()):
                for sname, srows in parsed.items():
                    if srows and isinstance(srows[0], dict):
                        hdrs = list(dict.fromkeys(str(k) for o in srows if isinstance(o, dict) for k in o.keys()))
                        sheets[str(sname)] = [hdrs] + [
                            [o.get(h, "") for h in hdrs] for o in srows if isinstance(o, dict)
                        ]
                    else:
                        sheets[str(sname)] = [r if isinstance(r, list) else [r] for r in srows]
            else:
                sheets["Sheet1"] = [list(parsed.keys()), list(parsed.values())]
        else:
            raise ValueError("JSON root must be an array of objects or an object.")
    else:
        raise ValueError("Upload an .xlsx, .csv, or .json file.")

    # 2. Export to target format
    if target == "xlsx":
        out_bytes = _rows_to_xlsx(sheets)
        return ToolResult(
            data=out_bytes,
            filename=f"{stem}.xlsx",
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            details={"sheets": len(sheets)},
        )

    if target == "csv":
        if len(sheets) == 1:
            rows = next(iter(sheets.values()))
            sbuf = io.StringIO()
            csv.writer(sbuf).writerows(rows)
            return ToolResult(
                data=sbuf.getvalue().encode("utf-8-sig"),
                filename=f"{stem}.csv",
                media_type="text/csv; charset=utf-8",
                details={"rows": len(rows)},
            )
        entries: list[tuple[str, bytes]] = []
        for sname, rows in sheets.items():
            sbuf = io.StringIO()
            csv.writer(sbuf).writerows(rows)
            entries.append((f"{safe_stem(sname, 'sheet')}.csv", sbuf.getvalue().encode("utf-8-sig")))
        return ToolResult(
            data=bundle_zip(entries),
            filename=f"{stem}_csv_sheets.zip",
            media_type="application/zip",
            details={"sheets": len(entries)},
        )

    # target == "json"
    json_payload: dict[str, Any] | list[Any]
    converted_sheets: dict[str, list[dict[str, Any]]] = {}
    for sname, rows in sheets.items():
        if not rows:
            converted_sheets[sname] = []
            continue
        headers = [str(h) if h not in (None, "") else f"col_{i+1}" for i, h in enumerate(rows[0])]
        records = []
        for row in rows[1:]:
            rec = {headers[i]: (row[i] if i < len(row) else None) for i in range(len(headers))}
            records.append(rec)
        converted_sheets[sname] = records

    json_payload = (
        next(iter(converted_sheets.values()))
        if len(converted_sheets) == 1
        else converted_sheets
    )
    out_bytes = json.dumps(json_payload, indent=2, default=str).encode("utf-8")
    return ToolResult(
        data=out_bytes,
        filename=f"{stem}.json",
        media_type="application/json; charset=utf-8",
        details={"sheets": len(converted_sheets)},
    )


def text_or_markdown_to_pdf(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    raw_text = str(opts.get("text", "")).strip()
    title_stem = "document"
    if files:
        raw_text = files[0].data.decode("utf-8-sig", errors="replace").strip()
        title_stem = safe_stem(files[0].filename)
    if not raw_text:
        raise ValueError("Upload a .txt/.md file or paste text content.")

    styles = _build_pdf_styles()
    story: list[Any] = []
    for line in raw_text.splitlines():
        stripped = line.strip()
        if not stripped:
            story.append(Spacer(1, 5))
        elif stripped.startswith("### "):
            story.append(Paragraph(escape(stripped[4:]), styles["h3"]))
        elif stripped.startswith("## "):
            story.append(Paragraph(escape(stripped[3:]), styles["h2"]))
        elif stripped.startswith("# "):
            story.append(Paragraph(escape(stripped[2:]), styles["h1"]))
        elif stripped.startswith(("- ", "* ")):
            story.append(Paragraph(f"&bull; {escape(stripped[2:])}", styles["body"]))
        else:
            story.append(Paragraph(escape(stripped), styles["body"]))

    out_buf = io.BytesIO()
    pdf_doc = SimpleDocTemplate(
        out_buf,
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
    )
    pdf_doc.build(story)
    out_bytes = out_buf.getvalue()
    return ToolResult(
        data=out_bytes,
        filename=f"{title_stem}.pdf",
        media_type="application/pdf",
        details={"output_bytes": len(out_bytes)},
    )


def pdf_to_excel(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    item = files[0]
    try:
        pdf_doc = fitz.open(stream=item.data, filetype="pdf")
    except Exception as exc:
        raise ValueError(f"Could not open '{item.filename}' as a valid PDF.") from exc

    if pdf_doc.needs_pass:
        pdf_doc.close()
        raise ValueError("PDF is password-protected. Unlock it first with Unlock PDF.")

    sheets: dict[str, list[list[Any]]] = {}
    tables_found = 0
    try:
        page_count = pdf_doc.page_count
        for idx, page in enumerate(pdf_doc, start=1):
            page_tables = []
            if hasattr(page, "find_tables"):
                finder = page.find_tables()
                page_tables = list(getattr(finder, "tables", []) or [])

            if page_tables:
                for t_idx, tbl in enumerate(page_tables, start=1):
                    extracted = tbl.extract() or []
                    cleaned_rows = [
                        [("" if cell is None else str(cell).replace("\n", " ").strip()) for cell in row]
                        for row in extracted
                    ]
                    if cleaned_rows:
                        sheet_name = f"P{idx}_T{t_idx}" if len(page_tables) > 1 else f"Page_{idx}"
                        sheets[sheet_name] = cleaned_rows
                        tables_found += 1
            else:
                lines = [ln.strip() for ln in page.get_text("text").splitlines() if ln.strip()]
                if lines:
                    sheets[f"Page_{idx}_Text"] = [["Line", "Content"]] + [
                        [i + 1, ln] for i, ln in enumerate(lines)
                    ]
    finally:
        pdf_doc.close()

    if not sheets:
        sheets["Sheet1"] = [["Notice"], ["No extractable tables or text found in PDF."]]

    out_bytes = _rows_to_xlsx(sheets)
    stem = safe_stem(item.filename)
    return ToolResult(
        data=out_bytes,
        filename=f"{stem}.xlsx",
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        details={"pages": page_count, "tables_detected": tables_found, "sheets": len(sheets)},
    )


def pdf_to_pptx(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    item = files[0]
    dpi = max(96, min(220, int(opts.get("dpi", 150))))
    try:
        pdf_doc = fitz.open(stream=item.data, filetype="pdf")
    except Exception as exc:
        raise ValueError(f"Could not open '{item.filename}' as a valid PDF.") from exc

    if pdf_doc.needs_pass:
        pdf_doc.close()
        raise ValueError("PDF is password-protected. Unlock it first with Unlock PDF.")

    prs = Presentation()
    blank_layout = prs.slide_layouts[6]
    try:
        first_rect = pdf_doc[0].rect
        prs.slide_width = Inches(first_rect.width / 72.0)
        prs.slide_height = Inches(first_rect.height / 72.0)
        matrix = fitz.Matrix(dpi / 72.0, dpi / 72.0)
        slide_count = pdf_doc.page_count

        for page in pdf_doc:
            pix = page.get_pixmap(matrix=matrix, alpha=False)
            img_buf = io.BytesIO(pix.tobytes("png"))
            slide = prs.slides.add_slide(blank_layout)
            slide.shapes.add_picture(
                img_buf,
                0,
                0,
                width=prs.slide_width,
                height=prs.slide_height,
            )
    finally:
        pdf_doc.close()

    out_buf = io.BytesIO()
    prs.save(out_buf)
    out_bytes = out_buf.getvalue()
    stem = safe_stem(item.filename)
    return ToolResult(
        data=out_bytes,
        filename=f"{stem}.pptx",
        media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        details={"slides": slide_count, "dpi": dpi},
    )


def pptx_to_pdf(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    item = files[0]
    try:
        prs = Presentation(io.BytesIO(item.data))
    except Exception as exc:
        raise ValueError(f"Could not read '{item.filename}' as a .pptx PowerPoint file.") from exc

    styles = _build_pdf_styles()
    story: list[Any] = []
    slide_count = len(prs.slides)

    for s_idx, slide in enumerate(prs.slides, start=1):
        if s_idx > 1:
            story.append(PageBreak())
        story.append(Paragraph(f"Slide {s_idx}", styles["h3"]))

        title_shape = slide.shapes.title
        if title_shape and title_shape.has_text_frame and title_shape.text.strip():
            story.append(Paragraph(escape(title_shape.text.strip()), styles["h1"]))

        for shape in slide.shapes:
            if shape == title_shape:
                continue
            if shape.has_text_frame:
                for p in shape.text_frame.paragraphs:
                    txt = p.text.strip()
                    if txt:
                        prefix = "&bull; " if p.level > 0 else ""
                        story.append(Paragraph(f"{prefix}{escape(txt)}", styles["body"]))
            if shape.has_table:
                tbl_rows = []
                for r_idx, row in enumerate(shape.table.rows):
                    c_style = styles["cell_hdr"] if r_idx == 0 else styles["cell"]
                    cells = []
                    for cell in row.cells:
                        txt = escape(cell.text.strip() or " ")
                        if r_idx == 0:
                            txt = f"<b>{txt}</b>"
                        cells.append(Paragraph(txt, c_style))
                    tbl_rows.append(cells)
                if tbl_rows:
                    col_count = max(len(r) for r in tbl_rows)
                    col_w = (A4[0] - 36 * mm) / max(1, col_count)
                    rl_tbl = Table(tbl_rows, colWidths=[col_w] * col_count, repeatRows=1)
                    rl_tbl.setStyle(
                        TableStyle(
                            [
                                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E293B")),
                                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                                ("TOPPADDING", (0, 0), (-1, -1), 4),
                                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                            ]
                        )
                    )
                    story.append(Spacer(1, 6))
                    story.append(rl_tbl)
                    story.append(Spacer(1, 8))

    if not story:
        story.append(Paragraph("(Empty presentation)", styles["body"]))

    out_buf = io.BytesIO()
    pdf_doc = SimpleDocTemplate(
        out_buf,
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
    )
    pdf_doc.build(story)
    out_bytes = out_buf.getvalue()
    stem = safe_stem(item.filename)
    return ToolResult(
        data=out_bytes,
        filename=f"{stem}.pdf",
        media_type="application/pdf",
        details={"slides_converted": slide_count, "output_bytes": len(out_bytes)},
    )


class _SimpleHTMLCollector(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.blocks: list[tuple[str, str]] = []
        self._current_tag = "p"
        self._buf: list[str] = []
        self._skip = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        if t in ("script", "style"):
            self._skip = True
            return
        if t in ("h1", "h2", "h3", "p", "li"):
            self._flush()
            self._current_tag = t
        elif t == "br":
            self._buf.append("\n")

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t in ("script", "style"):
            self._skip = False
            return
        if t in ("h1", "h2", "h3", "p", "li", "div", "tr"):
            self._flush()

    def handle_data(self, data: str) -> None:
        if not self._skip:
            self._buf.append(data)

    def _flush(self) -> None:
        text = " ".join("".join(self._buf).split()).strip()
        if text:
            self.blocks.append((self._current_tag, text))
        self._buf.clear()


def html_to_pdf(files: list[UploadedItem], opts: dict[str, Any]) -> ToolResult:
    raw_html = str(opts.get("html", "")).strip()
    stem = "webpage"
    if files:
        raw_html = files[0].data.decode("utf-8-sig", errors="replace").strip()
        stem = safe_stem(files[0].filename)
    if not raw_html:
        raise ValueError("Upload an .html file or paste HTML markup.")

    collector = _SimpleHTMLCollector()
    collector.feed(raw_html)
    collector._flush()

    styles = _build_pdf_styles()
    story: list[Any] = []
    for tag, text in collector.blocks:
        safe_txt = escape(text)
        if tag == "h1":
            story.append(Paragraph(safe_txt, styles["h1"]))
        elif tag == "h2":
            story.append(Paragraph(safe_txt, styles["h2"]))
        elif tag == "h3":
            story.append(Paragraph(safe_txt, styles["h3"]))
        elif tag == "li":
            story.append(Paragraph(f"&bull; {safe_txt}", styles["body"]))
        else:
            story.append(Paragraph(safe_txt, styles["body"]))

    if not story:
        story.append(Paragraph(escape(raw_html[:2000]), styles["body"]))

    blocks_rendered = len(story)
    out_buf = io.BytesIO()
    pdf_doc = SimpleDocTemplate(
        out_buf,
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
    )
    pdf_doc.build(story)
    out_bytes = out_buf.getvalue()
    return ToolResult(
        data=out_bytes,
        filename=f"{stem}.pdf",
        media_type="application/pdf",
        details={"blocks_rendered": blocks_rendered, "output_bytes": len(out_bytes)},
    )
