// 100% Client-Side Processing Engines for FileForge Web

let _pdfLibPromise = null;
let _jszipPromise = null;
let _pdfjsPromise = null;
let _xlsxPromise = null;
let _qrPromise = null;

export function loadPdfLib() {
  if (!_pdfLibPromise) {
    _pdfLibPromise = import("https://cdn.jsdelivr.net/npm/pdf-lib@1.17.1/+esm");
  }
  return _pdfLibPromise;
}

export function loadJSZip() {
  if (!_jszipPromise) {
    _jszipPromise = import("https://cdn.jsdelivr.net/npm/jszip@3.10.1/+esm").then(
      (m) => m.default || m
    );
  }
  return _jszipPromise;
}

export async function loadPdfJs() {
  if (!_pdfjsPromise) {
    _pdfjsPromise = import(
      "https://cdn.jsdelivr.net/npm/pdfjs-dist@4.8.69/build/pdf.min.mjs"
    ).then((pdfjs) => {
      pdfjs.GlobalWorkerOptions.workerSrc =
        "https://cdn.jsdelivr.net/npm/pdfjs-dist@4.8.69/build/pdf.worker.min.mjs";
      return pdfjs;
    });
  }
  return _pdfjsPromise;
}

export function loadXlsx() {
  if (!_xlsxPromise) {
    _xlsxPromise = import("https://cdn.jsdelivr.net/npm/xlsx@0.18.5/+esm");
  }
  return _xlsxPromise;
}

export function loadQRCode() {
  if (!_qrPromise) {
    _qrPromise = import("https://cdn.jsdelivr.net/npm/qrcode@1.5.4/+esm").then(
      (m) => m.default || m
    );
  }
  return _qrPromise;
}

function safeStem(filename, fallback = "document") {
  const base = (filename || fallback).replace(/\.[^.]+$/, "");
  return base.replace(/[^A-Za-z0-9._-]+/g, "_").replace(/^[._-]+|[._-]+$/g, "") || fallback;
}

function parseHexRgb(hex, fallback = [0.4, 0.45, 0.54]) {
  let clean = (hex || "").trim().replace(/^#/, "");
  if (clean.length === 3) clean = clean.split("").map((c) => c + c).join("");
  if (clean.length !== 6) return fallback;
  const r = parseInt(clean.slice(0, 2), 16) / 255;
  const g = parseInt(clean.slice(2, 4), 16) / 255;
  const b = parseInt(clean.slice(4, 6), 16) / 255;
  if ([r, g, b].some(Number.isNaN)) return fallback;
  return [r, g, b];
}

function parsePageRanges(spec, totalPages) {
  if (totalPages <= 0) throw new Error("Document has no pages.");
  const raw = (spec || "").trim();
  if (!raw || raw.toLowerCase() === "all") {
    return Array.from({ length: totalPages }, (_, i) => i);
  }
  const indices = [];
  const seen = new Set();
  for (const part of raw.split(",")) {
    const tok = part.trim();
    if (!tok) continue;
    if (tok.includes("-")) {
      const [aStr, bStr] = tok.split("-", 2).map((s) => s.trim());
      const start = aStr ? parseInt(aStr, 10) : 1;
      const end = bStr ? parseInt(bStr, 10) : totalPages;
      if (Number.isNaN(start) || Number.isNaN(end) || start < 1 || end > totalPages || start > end) {
        throw new Error(`Invalid page range '${tok}' for ${totalPages}-page PDF.`);
      }
      for (let p = start; p <= end; p++) {
        if (!seen.has(p - 1)) {
          seen.add(p - 1);
          indices.push(p - 1);
        }
      }
    } else {
      const p = parseInt(tok, 10);
      if (Number.isNaN(p) || p < 1 || p > totalPages) {
        throw new Error(`Page ${tok} is out of range (1-${totalPages}).`);
      }
      if (!seen.has(p - 1)) {
        seen.add(p - 1);
        indices.push(p - 1);
      }
    }
  }
  if (!indices.length) throw new Error("No valid pages selected.");
  return indices;
}

async function bundleZip(entries) {
  const JSZip = await loadJSZip();
  const zip = new JSZip();
  const used = new Map();
  for (const [name, data] of entries) {
    let outName = name || "file";
    const count = used.get(outName) || 0;
    used.set(outName, count + 1);
    if (count > 0) {
      const dot = outName.lastIndexOf(".");
      outName =
        dot > 0
          ? `${outName.slice(0, dot)}_${count}${outName.slice(dot)}`
          : `${outName}_${count}`;
    }
    zip.file(outName, data);
  }
  return zip.generateAsync({ type: "blob", compression: "DEFLATE" });
}

function makeBlobResult(blob, filename, details = {}) {
  return { blob, filename, details };
}

async function fileToImageBitmap(file) {
  const url = URL.createObjectURL(file);
  try {
    const img = new Image();
    img.decoding = "async";
    await new Promise((resolve, reject) => {
      img.onload = resolve;
      img.onerror = () => reject(new Error(`Could not load '${file.name}' as an image.`));
      img.src = url;
    });
    return img;
  } finally {
    URL.revokeObjectURL(url);
  }
}

function canvasToBlob(canvas, mime, quality = 0.9) {
  return new Promise((resolve, reject) => {
    canvas.toBlob(
      (b) => (b ? resolve(b) : reject(new Error("Image encoding failed."))),
      mime,
      quality
    );
  });
}

function mimeForExt(ext) {
  const e = ext.toLowerCase();
  if (e === "jpg" || e === "jpeg") return "image/jpeg";
  if (e === "webp") return "image/webp";
  return "image/png";
}

function extFromFile(file) {
  const m = (file.name || "").toLowerCase().match(/\.(jpg|jpeg|png|webp)$/);
  if (!m) return "png";
  return m[1] === "jpeg" ? "jpg" : m[1];
}

// --- PDF SUITE ---

export async function mergePdfs(files) {
  if (files.length < 2) throw new Error("Upload at least 2 PDF files to merge.");
  const { PDFDocument } = await loadPdfLib();
  const out = await PDFDocument.create();
  for (const f of files) {
    const src = await PDFDocument.load(await f.arrayBuffer());
    const copied = await out.copyPages(src, src.getPageIndices());
    copied.forEach((p) => out.addPage(p));
  }
  const bytes = await out.save();
  return makeBlobResult(
    new Blob([bytes], { type: "application/pdf" }),
    `${safeStem(files[0].name)}_merged.pdf`,
    { files_merged: files.length, pages: out.getPageCount() }
  );
}

export async function splitPdf(files, opts) {
  const file = files[0];
  const { PDFDocument } = await loadPdfLib();
  const src = await PDFDocument.load(await file.arrayBuffer());
  const total = src.getPageCount();
  const mode = String(opts.mode || "all").toLowerCase();
  const stem = safeStem(file.name);

  if (mode === "extract") {
    const indices = parsePageRanges(opts.pages, total);
    const out = await PDFDocument.create();
    const copied = await out.copyPages(src, indices);
    copied.forEach((p) => out.addPage(p));
    const bytes = await out.save();
    return makeBlobResult(
      new Blob([bytes], { type: "application/pdf" }),
      `${stem}_extracted.pdf`,
      { pages_extracted: indices.length, total_pages: total }
    );
  }

  const indices = opts.pages ? parsePageRanges(opts.pages, total) : src.getPageIndices();
  const entries = [];
  for (const idx of indices) {
    const pageDoc = await PDFDocument.create();
    const [copied] = await pageDoc.copyPages(src, [idx]);
    pageDoc.addPage(copied);
    const bytes = await pageDoc.save();
    entries.push([`${stem}_page_${String(idx + 1).padStart(3, "0")}.pdf`, bytes]);
  }
  const zipBlob = await bundleZip(entries);
  return makeBlobResult(zipBlob, `${stem}_split_pages.zip`, {
    files_created: entries.length,
    total_pages: total,
  });
}

export async function removePdfPages(files, opts) {
  const file = files[0];
  const { PDFDocument } = await loadPdfLib();
  const src = await PDFDocument.load(await file.arrayBuffer());
  const total = src.getPageCount();
  const removeSet = new Set(parsePageRanges(opts.pages || "1", total));
  if (removeSet.size >= total) throw new Error("Cannot remove every page from the PDF.");
  const keep = src.getPageIndices().filter((i) => !removeSet.has(i));
  const out = await PDFDocument.create();
  const copied = await out.copyPages(src, keep);
  copied.forEach((p) => out.addPage(p));
  const bytes = await out.save();
  return makeBlobResult(
    new Blob([bytes], { type: "application/pdf" }),
    `${safeStem(file.name)}_trimmed.pdf`,
    { removed_pages: removeSet.size, remaining_pages: keep.length }
  );
}

export async function rotatePdf(files, opts) {
  const file = files[0];
  const angle = parseInt(opts.angle || "90", 10);
  const { PDFDocument, degrees } = await loadPdfLib();
  const doc = await PDFDocument.load(await file.arrayBuffer());
  const indices = parsePageRanges(opts.pages || "all", doc.getPageCount());
  for (const idx of indices) {
    const page = doc.getPage(idx);
    const cur = page.getRotation().angle || 0;
    page.setRotation(degrees((cur + angle) % 360));
  }
  const bytes = await doc.save();
  return makeBlobResult(
    new Blob([bytes], { type: "application/pdf" }),
    `${safeStem(file.name)}_rotated.pdf`,
    { rotated_pages: indices.length, angle }
  );
}

export async function organizePdf(files, opts) {
  const file = files[0];
  const { PDFDocument } = await loadPdfLib();
  const src = await PDFDocument.load(await file.arrayBuffer());
  const total = src.getPageCount();
  const mode = String(opts.mode || "custom").toLowerCase();
  let indices = [];

  if (mode === "reverse") {
    indices = Array.from({ length: total }, (_, i) => total - 1 - i);
  } else if (mode === "odd_only") {
    indices = src.getPageIndices().filter((i) => (i + 1) % 2 === 1);
  } else if (mode === "even_only") {
    indices = src.getPageIndices().filter((i) => (i + 1) % 2 === 0);
  } else {
    const spec = (opts.order || "").trim();
    if (!spec) throw new Error("Enter a custom page sequence (e.g. 3, 1, 2).");
    for (const part of spec.split(",")) {
      const tok = part.trim();
      if (!tok) continue;
      if (tok.includes("-")) {
        const [aS, bS] = tok.split("-", 2).map((s) => s.trim());
        const a = aS ? parseInt(aS, 10) : 1;
        const b = bS ? parseInt(bS, 10) : total;
        if (a < 1 || b < 1 || a > total || b > total) throw new Error(`Range '${tok}' out of bounds.`);
        const step = a <= b ? 1 : -1;
        for (let p = a; step > 0 ? p <= b : p >= b; p += step) indices.push(p - 1);
      } else {
        const p = parseInt(tok, 10);
        if (Number.isNaN(p) || p < 1 || p > total) throw new Error(`Page ${tok} out of bounds.`);
        indices.push(p - 1);
      }
    }
  }
  if (!indices.length) throw new Error("No pages selected.");
  const out = await PDFDocument.create();
  const copied = await out.copyPages(src, indices);
  copied.forEach((p) => out.addPage(p));
  const bytes = await out.save();
  return makeBlobResult(
    new Blob([bytes], { type: "application/pdf" }),
    `${safeStem(file.name)}_organized.pdf`,
    { output_pages: indices.length, mode }
  );
}

export async function imagesToPdf(files, opts) {
  const { PDFDocument } = await loadPdfLib();
  const doc = await PDFDocument.create();
  const pageSize = String(opts.page_size || "a4").toLowerCase();
  const marginMap = { none: 0, small: 24, medium: 48 };
  const margin = marginMap[opts.margin || "small"] ?? 24;

  for (const file of files) {
    const img = await fileToImageBitmap(file);
    const canvas = document.createElement("canvas");
    canvas.width = img.naturalWidth;
    canvas.height = img.naturalHeight;
    const ctx = canvas.getContext("2d");
    ctx.fillStyle = "#ffffff";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.drawImage(img, 0, 0);
    const jpgBlob = await canvasToBlob(canvas, "image/jpeg", 0.92);
    const embedded = await doc.embedJpg(await jpgBlob.arrayBuffer());
    const wPx = img.naturalWidth;
    const hPx = img.naturalHeight;

    if (pageSize === "fit") {
      const pw = wPx * 0.75;
      const ph = hPx * 0.75;
      const page = doc.addPage([pw, ph]);
      page.drawImage(embedded, { x: 0, y: 0, width: pw, height: ph });
    } else {
      let [pw, ph] = pageSize === "letter" ? [612, 792] : [595.28, 841.89];
      if (wPx > hPx) [pw, ph] = [ph, pw];
      const page = doc.addPage([pw, ph]);
      const availW = Math.max(10, pw - 2 * margin);
      const availH = Math.max(10, ph - 2 * margin);
      const scale = Math.min(availW / wPx, availH / hPx);
      const dw = wPx * scale;
      const dh = hPx * scale;
      page.drawImage(embedded, {
        x: (pw - dw) / 2,
        y: (ph - dh) / 2,
        width: dw,
        height: dh,
      });
    }
  }
  const bytes = await doc.save();
  return makeBlobResult(
    new Blob([bytes], { type: "application/pdf" }),
    `${safeStem(files[0].name)}_converted.pdf`,
    { images_combined: files.length, page_size: pageSize }
  );
}

export async function pdfToImages(files, opts) {
  const file = files[0];
  const fmt = String(opts.format || "jpg").toLowerCase() === "png" ? "png" : "jpg";
  const dpi = Math.max(72, Math.min(300, parseInt(opts.dpi || "150", 10)));
  const pdfjs = await loadPdfJs();
  const pdf = await pdfjs.getDocument({ data: await file.arrayBuffer() }).promise;
  const indices = parsePageRanges(opts.pages || "all", pdf.numPages);
  const scale = dpi / 72;
  const stem = safeStem(file.name);
  const rendered = [];

  for (const idx of indices) {
    const page = await pdf.getPage(idx + 1);
    const viewport = page.getViewport({ scale });
    const canvas = document.createElement("canvas");
    canvas.width = Math.ceil(viewport.width);
    canvas.height = Math.ceil(viewport.height);
    const ctx = canvas.getContext("2d");
    await page.render({ canvasContext: ctx, viewport }).promise;
    const blob = await canvasToBlob(canvas, mimeForExt(fmt), 0.9);
    rendered.push([`${stem}_page_${String(idx + 1).padStart(3, "0")}.${fmt}`, blob]);
  }

  if (rendered.length === 1) {
    return makeBlobResult(rendered[0][1], rendered[0][0], { pages_converted: 1, dpi, format: fmt });
  }
  const zipBlob = await bundleZip(rendered);
  return makeBlobResult(zipBlob, `${stem}_images.zip`, {
    pages_converted: rendered.length,
    dpi,
    format: fmt,
  });
}

export async function watermarkPdf(files, opts) {
  const file = files[0];
  const text = (opts.text || "CONFIDENTIAL").trim();
  if (!text) throw new Error("Watermark text cannot be empty.");
  const fontSize = Math.max(12, Math.min(120, parseFloat(opts.font_size || "42")));
  const opacity = Math.max(0.08, Math.min(0.9, parseFloat(opts.opacity || "0.25")));
  const [r, g, b] = parseHexRgb(opts.color || "#64748B");

  const { PDFDocument, StandardFonts, rgb, degrees } = await loadPdfLib();
  const doc = await PDFDocument.load(await file.arrayBuffer());
  const font = await doc.embedFont(StandardFonts.HelveticaBold);

  for (const page of doc.getPages()) {
    const { width, height } = page.getSize();
    const tw = font.widthOfTextAtSize(text, fontSize);
    page.drawText(text, {
      x: Math.max(20, (width - tw * 0.7) / 2),
      y: height * 0.42,
      size: fontSize,
      font,
      color: rgb(r, g, b),
      opacity,
      rotate: degrees(28),
    });
  }
  const bytes = await doc.save();
  return makeBlobResult(
    new Blob([bytes], { type: "application/pdf" }),
    `${safeStem(file.name)}_watermarked.pdf`,
    { pages_watermarked: doc.getPageCount() }
  );
}

export async function addPageNumbers(files, opts) {
  const file = files[0];
  const pos = String(opts.position || "bottom-center").toLowerCase();
  const fmt = String(opts.format || "number_of_total").toLowerCase();
  const start = Math.max(1, parseInt(opts.start_from || "1", 10));
  const { PDFDocument, StandardFonts, rgb } = await loadPdfLib();
  const doc = await PDFDocument.load(await file.arrayBuffer());
  const font = await doc.embedFont(StandardFonts.Helvetica);
  const pages = doc.getPages();
  const total = pages.length;

  pages.forEach((page, i) => {
    const num = start + i;
    const endNum = start + total - 1;
    const label =
      fmt === "number_only"
        ? String(num)
        : fmt === "page_x_of_y"
        ? `Page ${num} of ${endNum}`
        : `${num} / ${endNum}`;
    const { width, height } = page.getSize();
    const size = 11;
    const tw = font.widthOfTextAtSize(label, size);
    const y = pos.startsWith("top") ? height - 26 : 18;
    const x = pos.endsWith("left")
      ? 28
      : pos.endsWith("right")
      ? width - tw - 28
      : (width - tw) / 2;
    page.drawText(label, { x, y, size, font, color: rgb(0.2, 0.23, 0.28) });
  });

  const bytes = await doc.save();
  return makeBlobResult(
    new Blob([bytes], { type: "application/pdf" }),
    `${safeStem(file.name)}_numbered.pdf`,
    { pages_numbered: total, position: pos }
  );
}

export async function signPdf(files, opts) {
  const file = files[0];
  const signer = (opts.signer || "Authorized Signature").trim();
  if (!signer) throw new Error("Enter signature text.");
  const includeDate = String(opts.include_date || "true") === "true";
  const pos = String(opts.position || "bottom-right").toLowerCase();
  const target = String(opts.target_pages || "last").toLowerCase();
  const [r, g, b] = parseHexRgb(opts.color || "#1E3A8A", [0.12, 0.23, 0.54]);

  const { PDFDocument, StandardFonts, rgb } = await loadPdfLib();
  const doc = await PDFDocument.load(await file.arrayBuffer());
  const font = await doc.embedFont(StandardFonts.TimesRomanItalic);
  const dateFont = await doc.embedFont(StandardFonts.Helvetica);
  const pages = doc.getPages();
  const indices =
    target === "first"
      ? [0]
      : target === "all"
      ? pages.map((_, i) => i)
      : [pages.length - 1];

  const boxW = 185;
  const boxH = 50;
  const margin = 28;
  const today = new Date().toISOString().slice(0, 10);

  for (const idx of indices) {
    const page = pages[idx];
    const { width, height } = page.getSize();
    const x = pos.endsWith("left")
      ? margin
      : pos === "bottom-center"
      ? (width - boxW) / 2
      : width - margin - boxW;
    const y = pos.startsWith("top") ? height - margin - boxH : margin;

    page.drawRectangle({
      x,
      y,
      width: boxW,
      height: boxH,
      borderColor: rgb(r, g, b),
      borderWidth: 1.1,
      color: rgb(0.97, 0.98, 1),
      opacity: 0.9,
    });
    page.drawText(signer, {
      x: x + 10,
      y: y + (includeDate ? 24 : 18),
      size: 13,
      font,
      color: rgb(r, g, b),
    });
    if (includeDate) {
      page.drawText(`Signed ${today}`, {
        x: x + 10,
        y: y + 10,
        size: 9,
        font: dateFont,
        color: rgb(0.35, 0.4, 0.48),
      });
    }
  }

  const bytes = await doc.save();
  return makeBlobResult(
    new Blob([bytes], { type: "application/pdf" }),
    `${safeStem(file.name)}_signed.pdf`,
    { signed_pages: indices.length }
  );
}

export async function flattenPdf(files, opts) {
  const file = files[0];
  const mode = String(opts.mode || "rasterize").toLowerCase();
  const dpi = Math.max(72, Math.min(200, parseInt(opts.dpi || "140", 10)));
  const pdfjs = await loadPdfJs();
  const { PDFDocument } = await loadPdfLib();

  const srcPdf = await pdfjs.getDocument({ data: await file.arrayBuffer() }).promise;
  const outDoc = await PDFDocument.create();
  const scale = dpi / 72;

  for (let p = 1; p <= srcPdf.numPages; p++) {
    const page = await srcPdf.getPage(p);
    const vp = page.getViewport({ scale });
    const canvas = document.createElement("canvas");
    canvas.width = Math.ceil(vp.width);
    canvas.height = Math.ceil(vp.height);
    const ctx = canvas.getContext("2d");
    if (mode === "grayscale") ctx.filter = "grayscale(100%)";
    await page.render({ canvasContext: ctx, viewport: vp }).promise;

    const jpgBlob = await canvasToBlob(canvas, "image/jpeg", 0.88);
    const embedded = await outDoc.embedJpg(await jpgBlob.arrayBuffer());
    const origVp = page.getViewport({ scale: 1 });
    const outPage = outDoc.addPage([origVp.width, origVp.height]);
    outPage.drawImage(embedded, { x: 0, y: 0, width: origVp.width, height: origVp.height });
  }

  const bytes = await outDoc.save();
  return makeBlobResult(
    new Blob([bytes], { type: "application/pdf" }),
    `${safeStem(file.name)}_${mode === "grayscale" ? "grayscale" : "flattened"}.pdf`,
    { pages: srcPdf.numPages, mode }
  );
}

export async function scanToPdf(files, opts) {
  const style = String(opts.style || "crisp_color").toLowerCase();
  const pageSize = String(opts.page_size || "a4").toLowerCase();
  const { PDFDocument } = await loadPdfLib();
  const doc = await PDFDocument.create();

  for (const file of files) {
    const img = await fileToImageBitmap(file);
    const canvas = document.createElement("canvas");
    canvas.width = img.naturalWidth;
    canvas.height = img.naturalHeight;
    const ctx = canvas.getContext("2d");
    ctx.filter =
      style === "bw_document"
        ? "grayscale(100%) contrast(175%) brightness(106%)"
        : style === "grayscale"
        ? "grayscale(100%) contrast(125%)"
        : "contrast(120%) saturate(110%)";
    ctx.drawImage(img, 0, 0);

    const jpgBlob = await canvasToBlob(canvas, "image/jpeg", 0.88);
    const embedded = await doc.embedJpg(await jpgBlob.arrayBuffer());
    let [pw, ph] = pageSize === "letter" ? [612, 792] : [595.28, 841.89];
    if (img.naturalWidth > img.naturalHeight) [pw, ph] = [ph, pw];
    const page = doc.addPage([pw, ph]);
    const margin = 18;
    const scale = Math.min((pw - 2 * margin) / img.naturalWidth, (ph - 2 * margin) / img.naturalHeight);
    const dw = img.naturalWidth * scale;
    const dh = img.naturalHeight * scale;
    page.drawImage(embedded, { x: (pw - dw) / 2, y: (ph - dh) / 2, width: dw, height: dh });
  }

  const bytes = await doc.save();
  return makeBlobResult(
    new Blob([bytes], { type: "application/pdf" }),
    `${safeStem(files[0].name)}_scanned.pdf`,
    { pages_scanned: files.length, style }
  );
}

export async function editPdfMetadata(files, opts) {
  const file = files[0];
  const mode = String(opts.mode || "set").toLowerCase();
  const { PDFDocument } = await loadPdfLib();
  const doc = await PDFDocument.load(await file.arrayBuffer());
  if (mode === "wipe") {
    doc.setTitle("");
    doc.setAuthor("");
    doc.setSubject("");
    doc.setKeywords([]);
    doc.setCreator("");
    doc.setProducer("");
  } else {
    if (opts.title) doc.setTitle(opts.title.trim());
    if (opts.author) doc.setAuthor(opts.author.trim());
    if (opts.subject) doc.setSubject(opts.subject.trim());
    if (opts.keywords) {
      doc.setKeywords(opts.keywords.split(",").map((s) => s.trim()).filter(Boolean));
    }
  }
  const bytes = await doc.save();
  return makeBlobResult(
    new Blob([bytes], { type: "application/pdf" }),
    `${safeStem(file.name)}_${mode === "wipe" ? "clean_meta" : "metadata"}.pdf`,
    { pages: doc.getPageCount(), mode }
  );
}

export async function extractPdfText(files, opts) {
  const file = files[0];
  const asMd = String(opts.format || "txt").toLowerCase() === "md";
  const pdfjs = await loadPdfJs();
  const pdf = await pdfjs.getDocument({ data: await file.arrayBuffer() }).promise;
  const indices = parsePageRanges(opts.pages || "all", pdf.numPages);
  const chunks = [];

  for (const idx of indices) {
    const page = await pdf.getPage(idx + 1);
    const content = await page.getTextContent();
    const text = content.items.map((it) => it.str).join(" ").replace(/\s+/g, " ").trim();
    const hdr = asMd ? `## Page ${idx + 1}` : `--- Page ${idx + 1} ---`;
    chunks.push(`${hdr}\n\n${text || "(No selectable text)"}`);
  }

  const body = chunks.join("\n\n") + "\n";
  return makeBlobResult(
    new Blob([body], { type: "text/plain;charset=utf-8" }),
    `${safeStem(file.name)}_text.${asMd ? "md" : "txt"}`,
    { pages_extracted: indices.length, characters: body.length }
  );
}

export async function textToPdf(files, opts) {
  let raw = (opts.text || "").trim();
  let stem = "document";
  if (files.length) {
    raw = (await files[0].text()).trim();
    stem = safeStem(files[0].name);
  }
  if (!raw) throw new Error("Upload a .txt/.md file or paste text.");

  const { PDFDocument, StandardFonts, rgb } = await loadPdfLib();
  const doc = await PDFDocument.create();
  const regular = await doc.embedFont(StandardFonts.Helvetica);
  const bold = await doc.embedFont(StandardFonts.HelveticaBold);

  const pageW = 595.28;
  const pageH = 841.89;
  const margin = 48;
  const maxW = pageW - 2 * margin;
  let page = doc.addPage([pageW, pageH]);
  let y = pageH - margin;

  const ensureSpace = (needed) => {
    if (y - needed < margin) {
      page = doc.addPage([pageW, pageH]);
      y = pageH - margin;
    }
  };

  for (const rawLine of raw.split(/\r?\n/)) {
    let line = rawLine.trim();
    if (!line) {
      y -= 8;
      continue;
    }
    let font = regular;
    let size = 11;
    let leading = 16;
    if (line.startsWith("# ")) {
      line = line.slice(2);
      font = bold;
      size = 18;
      leading = 24;
    } else if (line.startsWith("## ")) {
      line = line.slice(3);
      font = bold;
      size = 14;
      leading = 20;
    } else if (line.startsWith("### ")) {
      line = line.slice(4);
      font = bold;
      size = 12;
      leading = 18;
    } else if (line.startsWith("- ") || line.startsWith("* ")) {
      line = `• ${line.slice(2)}`;
    }

    const words = line.split(/\s+/);
    let current = "";
    for (const w of words) {
      const candidate = current ? `${current} ${w}` : w;
      if (font.widthOfTextAtSize(candidate, size) > maxW && current) {
        ensureSpace(leading);
        page.drawText(current, { x: margin, y, size, font, color: rgb(0.1, 0.12, 0.16) });
        y -= leading;
        current = w;
      } else {
        current = candidate;
      }
    }
    if (current) {
      ensureSpace(leading);
      page.drawText(current, { x: margin, y, size, font, color: rgb(0.1, 0.12, 0.16) });
      y -= leading;
    }
  }

  const bytes = await doc.save();
  return makeBlobResult(new Blob([bytes], { type: "application/pdf" }), `${stem}.pdf`, {
    pages: doc.getPageCount(),
  });
}

// --- IMAGE STUDIO (100% Canvas) ---

function applySharpenConvolution(ctx, w, h, strength = 0.35) {
  const imgData = ctx.getImageData(0, 0, w, h);
  const src = imgData.data;
  const out = new Uint8ClampedArray(src);
  const c = 1 + 4 * strength;
  const s = -strength;

  for (let y = 1; y < h - 1; y++) {
    for (let x = 1; x < w - 1; x++) {
      const idx = (y * w + x) * 4;
      for (let ch = 0; ch < 3; ch++) {
        const val =
          src[idx + ch] * c +
          src[((y - 1) * w + x) * 4 + ch] * s +
          src[((y + 1) * w + x) * 4 + ch] * s +
          src[(y * w + (x - 1)) * 4 + ch] * s +
          src[(y * w + (x + 1)) * 4 + ch] * s;
        out[idx + ch] = val < 0 ? 0 : val > 255 ? 255 : val;
      }
    }
  }
  imgData.data.set(out);
  ctx.putImageData(imgData, 0, 0);
}

async function runImageBatch(files, suffix, worker, zipName) {
  if (!files.length) throw new Error("Upload at least 1 image file.");
  const results = [];
  let totalIn = 0;
  let totalOut = 0;
  let extra = {};

  for (const file of files) {
    totalIn += file.size;
    const img = await fileToImageBitmap(file);
    const { blob, ext, info } = await worker(img, file);
    totalOut += blob.size;
    extra = info || {};
    results.push([`${safeStem(file.name)}_${suffix}.${ext}`, blob]);
  }

  const savedPct = totalIn ? Math.round((1 - totalOut / totalIn) * 1000) / 10 : 0;
  const details = { files_processed: results.length, saved_percent: `${savedPct}%`, ...extra };
  if (results.length === 1) {
    return makeBlobResult(results[0][1], results[0][0], details);
  }
  return makeBlobResult(await bundleZip(results), zipName, details);
}

export function resizeImages(files, opts) {
  const mode = String(opts.mode || "dimensions").toLowerCase();
  const wOpt = parseInt(opts.width || "0", 10) || 0;
  const hOpt = parseInt(opts.height || "0", 10) || 0;
  const pct = Math.max(5, Math.min(500, parseInt(opts.percent || "50", 10)));
  const keepAspect = String(opts.keep_aspect || "true") === "true";
  const presets = {
    hd_1080p: [1920, 1080],
    square_1080: [1080, 1080],
    story_1080x1920: [1080, 1920],
    thumbnail_640: [640, 360],
  };

  return runImageBatch(
    files,
    "resized",
    async (img, file) => {
      const w = img.naturalWidth;
      const h = img.naturalHeight;
      let nw = w;
      let nh = h;

      if (mode === "percentage") {
        nw = Math.max(1, Math.round((w * pct) / 100));
        nh = Math.max(1, Math.round((h * pct) / 100));
      } else if (mode === "preset") {
        const [tw, th] = presets[opts.preset || "hd_1080p"] || [1920, 1080];
        if (keepAspect) {
          const s = Math.min(tw / w, th / h);
          nw = Math.max(1, Math.round(w * s));
          nh = Math.max(1, Math.round(h * s));
        } else {
          nw = tw;
          nh = th;
        }
      } else {
        if (wOpt <= 0 && hOpt <= 0) throw new Error("Provide a target width or height.");
        if (keepAspect) {
          if (wOpt > 0 && hOpt > 0) {
            const s = Math.min(wOpt / w, hOpt / h);
            nw = Math.max(1, Math.round(w * s));
            nh = Math.max(1, Math.round(h * s));
          } else if (wOpt > 0) {
            nw = wOpt;
            nh = Math.max(1, Math.round(h * (wOpt / w)));
          } else {
            nh = hOpt;
            nw = Math.max(1, Math.round(w * (hOpt / h)));
          }
        } else {
          nw = wOpt > 0 ? wOpt : w;
          nh = hOpt > 0 ? hOpt : h;
        }
      }
      if (Math.max(nw, nh) > 8192) throw new Error("Target dimensions exceed 8192px browser limit.");

      const canvas = document.createElement("canvas");
      canvas.width = nw;
      canvas.height = nh;
      const ctx = canvas.getContext("2d");
      ctx.imageSmoothingEnabled = true;
      ctx.imageSmoothingQuality = "high";
      ctx.drawImage(img, 0, 0, nw, nh);
      const ext = extFromFile(file);
      return {
        blob: await canvasToBlob(canvas, mimeForExt(ext), 0.9),
        ext,
        info: { dimensions: `${nw}x${nh}` },
      };
    },
    "resized_images.zip"
  );
}

export function enlargeImages(files, opts) {
  const scale = Math.max(2, Math.min(4, parseInt(opts.scale || "2", 10)));
  const enhanceMap = { subtle: 0.2, medium: 0.38, crisp: 0.58 };
  const strength = enhanceMap[opts.enhance || "medium"] ?? 0.38;

  return runImageBatch(
    files,
    `upscaled_${scale}x`,
    async (img, file) => {
      const nw = img.naturalWidth * scale;
      const nh = img.naturalHeight * scale;
      if (Math.max(nw, nh) > 8192) {
        throw new Error(`Upscaling by ${scale}x exceeds the 8192px canvas limit.`);
      }
      const canvas = document.createElement("canvas");
      canvas.width = nw;
      canvas.height = nh;
      const ctx = canvas.getContext("2d");
      ctx.imageSmoothingEnabled = true;
      ctx.imageSmoothingQuality = "high";
      ctx.drawImage(img, 0, 0, nw, nh);
      applySharpenConvolution(ctx, nw, nh, strength);
      const ext = extFromFile(file);
      return {
        blob: await canvasToBlob(canvas, mimeForExt(ext), 0.93),
        ext,
        info: { scale: `${scale}x`, dimensions: `${nw}x${nh}` },
      };
    },
    `upscaled_${scale}x.zip`
  );
}

export function compressImages(files, opts) {
  const quality = Math.max(15, Math.min(95, parseInt(opts.quality || "72", 10))) / 100;
  const target = String(opts.format || "keep").toLowerCase();
  return runImageBatch(
    files,
    "compressed",
    async (img, file) => {
      const ext = target === "keep" ? extFromFile(file) : target;
      const canvas = document.createElement("canvas");
      canvas.width = img.naturalWidth;
      canvas.height = img.naturalHeight;
      const ctx = canvas.getContext("2d");
      if (ext === "jpg") {
        ctx.fillStyle = "#ffffff";
        ctx.fillRect(0, 0, canvas.width, canvas.height);
      }
      ctx.drawImage(img, 0, 0);
      return {
        blob: await canvasToBlob(canvas, mimeForExt(ext), quality),
        ext,
        info: { quality: `${Math.round(quality * 100)}%` },
      };
    },
    "compressed_images.zip"
  );
}

export function convertImages(files, opts) {
  const target = String(opts.format || "webp").toLowerCase();
  const quality = Math.max(20, Math.min(98, parseInt(opts.quality || "90", 10))) / 100;
  return runImageBatch(
    files,
    `to_${target}`,
    async (img) => {
      const canvas = document.createElement("canvas");
      canvas.width = img.naturalWidth;
      canvas.height = img.naturalHeight;
      const ctx = canvas.getContext("2d");
      if (target === "jpg") {
        ctx.fillStyle = "#ffffff";
        ctx.fillRect(0, 0, canvas.width, canvas.height);
      }
      ctx.drawImage(img, 0, 0);
      return {
        blob: await canvasToBlob(canvas, mimeForExt(target), quality),
        ext: target,
        info: { format: target.toUpperCase() },
      };
    },
    `converted_${target}.zip`
  );
}

export function cropRotateImages(files, opts) {
  const rot = parseInt(opts.rotate || "0", 10);
  const flip = String(opts.flip || "none").toLowerCase();
  const aspect = String(opts.aspect || "none").toLowerCase();
  const ratios = { "1:1": 1, "16:9": 16 / 9, "4:3": 4 / 3, "4:5": 4 / 5, "9:16": 9 / 16 };

  return runImageBatch(
    files,
    "edited",
    async (img, file) => {
      const swap = rot === 90 || rot === 270;
      const rw = swap ? img.naturalHeight : img.naturalWidth;
      const rh = swap ? img.naturalWidth : img.naturalHeight;

      const tmp = document.createElement("canvas");
      tmp.width = rw;
      tmp.height = rh;
      const tctx = tmp.getContext("2d");
      tctx.translate(rw / 2, rh / 2);
      tctx.rotate((rot * Math.PI) / 180);
      tctx.scale(flip === "horizontal" ? -1 : 1, flip === "vertical" ? -1 : 1);
      tctx.drawImage(img, -img.naturalWidth / 2, -img.naturalHeight / 2);

      let outCanvas = tmp;
      if (ratios[aspect]) {
        const tr = ratios[aspect];
        const cr = rw / rh;
        let cw = rw;
        let ch = rh;
        let sx = 0;
        let sy = 0;
        if (cr > tr) {
          cw = Math.max(1, Math.round(rh * tr));
          sx = Math.floor((rw - cw) / 2);
        } else if (cr < tr) {
          ch = Math.max(1, Math.round(rw / tr));
          sy = Math.floor((rh - ch) / 2);
        }
        outCanvas = document.createElement("canvas");
        outCanvas.width = cw;
        outCanvas.height = ch;
        outCanvas.getContext("2d").drawImage(tmp, sx, sy, cw, ch, 0, 0, cw, ch);
      }

      const ext = extFromFile(file);
      return {
        blob: await canvasToBlob(outCanvas, mimeForExt(ext), 0.9),
        ext,
        info: { dimensions: `${outCanvas.width}x${outCanvas.height}` },
      };
    },
    "edited_images.zip"
  );
}

export function watermarkImages(files, opts) {
  const text = (opts.text || "© FileForge").trim();
  if (!text) throw new Error("Watermark text cannot be empty.");
  const pos = String(opts.position || "bottom-right").toLowerCase();
  const opacity = Math.max(0.1, Math.min(1, parseFloat(opts.opacity || "0.55")));

  return runImageBatch(
    files,
    "watermarked",
    async (img, file) => {
      const w = img.naturalWidth;
      const h = img.naturalHeight;
      const canvas = document.createElement("canvas");
      canvas.width = w;
      canvas.height = h;
      const ctx = canvas.getContext("2d");
      ctx.drawImage(img, 0, 0);

      const fontSize = Math.max(16, Math.min(96, Math.round(Math.min(w, h) * 0.045)));
      ctx.font = `700 ${fontSize}px system-ui, sans-serif`;
      const tw = ctx.measureText(text).width;
      const pad = Math.max(16, Math.round(fontSize * 0.6));
      let x = w - tw - pad;
      let y = h - pad;
      if (pos === "top-left") [x, y] = [pad, pad + fontSize];
      else if (pos === "top-right") [x, y] = [w - tw - pad, pad + fontSize];
      else if (pos === "bottom-left") [x, y] = [pad, h - pad];
      else if (pos === "center") [x, y] = [(w - tw) / 2, h / 2];

      ctx.globalAlpha = opacity;
      ctx.fillStyle = "rgba(0,0,0,0.65)";
      ctx.fillText(text, x + 2, y + 2);
      ctx.fillStyle = "#ffffff";
      ctx.fillText(text, x, y);

      const ext = extFromFile(file);
      return { blob: await canvasToBlob(canvas, mimeForExt(ext), 0.9), ext, info: { position: pos } };
    },
    "watermarked_images.zip"
  );
}

export function stripExifImages(files) {
  return runImageBatch(
    files,
    "clean",
    async (img, file) => {
      const canvas = document.createElement("canvas");
      canvas.width = img.naturalWidth;
      canvas.height = img.naturalHeight;
      canvas.getContext("2d").drawImage(img, 0, 0);
      const ext = extFromFile(file);
      return {
        blob: await canvasToBlob(canvas, mimeForExt(ext), 0.92),
        ext,
        info: { metadata_stripped: "true" },
      };
    },
    "clean_images.zip"
  );
}

export async function mergeImages(files, opts) {
  if (files.length < 2) throw new Error("Upload at least 2 images to combine.");
  const layout = String(opts.layout || "vertical").toLowerCase();
  const gap = Math.max(0, Math.min(80, parseInt(opts.gap || "12", 10)));
  const fmt = String(opts.format || "png").toLowerCase();
  const bgColor = opts.bg_color || "#FFFFFF";
  const imgs = await Promise.all(files.map(fileToImageBitmap));

  const canvas = document.createElement("canvas");
  const ctx = canvas.getContext("2d");

  if (layout === "horizontal") {
    const th = Math.min(Math.max(...imgs.map((i) => i.naturalHeight)), 1600);
    const dims = imgs.map((i) => [Math.max(1, Math.round((i.naturalWidth * th) / i.naturalHeight)), th]);
    canvas.width = dims.reduce((a, d) => a + d[0], 0) + gap * (imgs.length - 1);
    canvas.height = th;
    ctx.fillStyle = bgColor;
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    let x = 0;
    imgs.forEach((im, idx) => {
      ctx.drawImage(im, x, 0, dims[idx][0], th);
      x += dims[idx][0] + gap;
    });
  } else if (layout === "grid_2col") {
    const tw = Math.min(Math.max(...imgs.map((i) => i.naturalWidth)), 1000);
    const dims = imgs.map((i) => [tw, Math.max(1, Math.round((i.naturalHeight * tw) / i.naturalWidth))]);
    const rows = Math.ceil(imgs.length / 2);
    const rowH = [];
    for (let r = 0; r < rows; r++) {
      const a = dims[r * 2][1];
      const b = dims[r * 2 + 1]?.[1] || 0;
      rowH.push(Math.max(a, b));
    }
    canvas.width = tw * 2 + gap;
    canvas.height = rowH.reduce((a, b) => a + b, 0) + gap * Math.max(0, rows - 1);
    ctx.fillStyle = bgColor;
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    let y = 0;
    for (let r = 0; r < rows; r++) {
      for (let c = 0; c < 2; c++) {
        const idx = r * 2 + c;
        if (idx < imgs.length) ctx.drawImage(imgs[idx], c * (tw + gap), y, dims[idx][0], dims[idx][1]);
      }
      y += rowH[r] + gap;
    }
  } else {
    const tw = Math.min(Math.max(...imgs.map((i) => i.naturalWidth)), 1600);
    const dims = imgs.map((i) => [tw, Math.max(1, Math.round((i.naturalHeight * tw) / i.naturalWidth))]);
    canvas.width = tw;
    canvas.height = dims.reduce((a, d) => a + d[1], 0) + gap * (imgs.length - 1);
    ctx.fillStyle = bgColor;
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    let y = 0;
    imgs.forEach((im, idx) => {
      ctx.drawImage(im, 0, y, tw, dims[idx][1]);
      y += dims[idx][1] + gap;
    });
  }

  return makeBlobResult(
    await canvasToBlob(canvas, mimeForExt(fmt), 0.92),
    `${safeStem(files[0].name)}_${layout}.${fmt}`,
    { images_merged: files.length, dimensions: `${canvas.width}x${canvas.height}` }
  );
}

export function filterImages(files, opts) {
  const effect = String(opts.effect || "autocontrast").toLowerCase();
  const filterMap = {
    autocontrast: "contrast(135%) saturate(110%)",
    grayscale: "grayscale(100%)",
    sepia: "sepia(100%)",
    brighten: "brightness(125%)",
    blur: "blur(3px)",
    invert: "invert(100%)",
  };
  return runImageBatch(
    files,
    effect,
    async (img, file) => {
      const canvas = document.createElement("canvas");
      canvas.width = img.naturalWidth;
      canvas.height = img.naturalHeight;
      const ctx = canvas.getContext("2d");
      if (filterMap[effect]) ctx.filter = filterMap[effect];
      ctx.drawImage(img, 0, 0);
      if (effect === "sharpen") {
        ctx.filter = "none";
        applySharpenConvolution(ctx, canvas.width, canvas.height, 0.5);
      }
      const ext = extFromFile(file);
      return { blob: await canvasToBlob(canvas, mimeForExt(ext), 0.9), ext, info: { effect } };
    },
    `${effect}_images.zip`
  );
}

// --- OFFICE & UTILITIES ---

export async function spreadsheetConvert(files, opts) {
  const file = files[0];
  const target = String(opts.format || "csv").toLowerCase();
  const XLSX = await loadXlsx();
  const ext = (file.name.split(".").pop() || "").toLowerCase();
  const stem = safeStem(file.name);

  let wb;
  if (ext === "json") {
    const parsed = JSON.parse(await file.text());
    wb = XLSX.utils.book_new();
    if (Array.isArray(parsed)) {
      XLSX.utils.book_append_sheet(wb, XLSX.utils.json_to_sheet(parsed), "Sheet1");
    } else if (parsed && typeof parsed === "object") {
      for (const [name, rows] of Object.entries(parsed)) {
        const arr = Array.isArray(rows) ? rows : [rows];
        XLSX.utils.book_append_sheet(wb, XLSX.utils.json_to_sheet(arr), name.slice(0, 31) || "Sheet1");
      }
    } else {
      throw new Error("JSON must be an array of objects or an object.");
    }
  } else {
    wb = XLSX.read(await file.arrayBuffer(), { type: "array" });
  }

  if (target === "xlsx") {
    const out = XLSX.write(wb, { bookType: "xlsx", type: "array" });
    return makeBlobResult(
      new Blob([out], {
        type: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
      }),
      `${stem}.xlsx`,
      { sheets: wb.SheetNames.length }
    );
  }

  if (target === "csv") {
    if (wb.SheetNames.length === 1) {
      const csvText = XLSX.utils.sheet_to_csv(wb.Sheets[wb.SheetNames[0]]);
      return makeBlobResult(new Blob([csvText], { type: "text/csv;charset=utf-8" }), `${stem}.csv`, {
        sheets: 1,
      });
    }
    const entries = wb.SheetNames.map((n) => [
      `${safeStem(n, "sheet")}.csv`,
      XLSX.utils.sheet_to_csv(wb.Sheets[n]),
    ]);
    return makeBlobResult(await bundleZip(entries), `${stem}_csv_sheets.zip`, {
      sheets: entries.length,
    });
  }

  const outObj = {};
  for (const name of wb.SheetNames) {
    outObj[name] = XLSX.utils.sheet_to_json(wb.Sheets[name]);
  }
  const payload = wb.SheetNames.length === 1 ? outObj[wb.SheetNames[0]] : outObj;
  const jsonStr = JSON.stringify(payload, null, 2);
  return makeBlobResult(new Blob([jsonStr], { type: "application/json;charset=utf-8" }), `${stem}.json`, {
    sheets: wb.SheetNames.length,
  });
}

export async function createZip(files, opts) {
  if (!files.length) throw new Error("Upload at least 1 file.");
  const name = safeStem(opts.archive_name || "bundle", "bundle");
  const entries = await Promise.all(files.map(async (f) => [f.name, await f.arrayBuffer()]));
  const zipBlob = await bundleZip(entries);
  return makeBlobResult(zipBlob, `${name}.zip`, { files_archived: files.length });
}

export async function generateQrCode(_files, opts) {
  const content = (opts.content || "").trim();
  if (!content) throw new Error("Enter a URL or text to encode.");
  const QRCode = await loadQRCode();
  const scale = Math.max(4, Math.min(24, parseInt(opts.box_size || "10", 10)));
  const canvas = document.createElement("canvas");
  await QRCode.toCanvas(canvas, content, {
    scale,
    margin: 3,
    color: { dark: opts.fg_color || "#111827", light: opts.bg_color || "#FFFFFF" },
  });
  const blob = await canvasToBlob(canvas, "image/png", 1.0);
  return makeBlobResult(blob, "qrcode.png", { dimensions: `${canvas.width}x${canvas.height}` });
}
