import * as eng from "./engines.js";

const ICONS = {
  layers: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/></svg>',
  scissors: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="6" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><line x1="20" y1="4" x2="8.12" y2="15.88"/><line x1="14.47" y1="14.48" x2="20" y2="20"/><line x1="8.12" y1="8.12" x2="12" y2="12"/></svg>',
  trash: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14H6L5 6"/><path d="M10 11v6"/><path d="M14 11v6"/></svg>',
  rotate: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 12a9 9 0 1 1-3-6.7"/><polyline points="21 3 21 9 15 9"/></svg>',
  maximize: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="15 3 21 3 21 9"/><polyline points="9 21 3 21 3 15"/><line x1="21" y1="3" x2="14" y2="10"/><line x1="3" y1="21" x2="10" y2="14"/></svg>',
  minimize: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="4 14 10 14 10 20"/><polyline points="20 10 14 10 14 4"/><line x1="14" y1="10" x2="21" y2="3"/><line x1="3" y1="21" x2="10" y2="14"/></svg>',
  image: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8.5" cy="8.5" r="1.5"/><polyline points="21 15 16 10 5 21"/></svg>',
  "file-plus": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="12" y1="18" x2="12" y2="12"/><line x1="9" y1="15" x2="15" y2="15"/></svg>',
  stamp: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M5 20h14"/><path d="M7 16h10l-1-4H8l-1 4z"/><path d="M12 12V7a2 2 0 1 0-4 0"/></svg>',
  hash: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="4" y1="9" x2="20" y2="9"/><line x1="4" y1="15" x2="20" y2="15"/><line x1="10" y1="3" x2="8" y2="21"/><line x1="16" y1="3" x2="14" y2="21"/></svg>',
  "file-text": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>',
  "file-edit": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4Z"/></svg>',
  sparkles: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="m12 3-1.9 5.8L4.3 10.7l5.8 1.9L12 18.4l1.9-5.8 5.8-1.9-5.8-1.9Z"/></svg>',
  refresh: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="23 4 23 10 17 10"/><polyline points="1 20 1 14 7 14"/><path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15"/></svg>',
  crop: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M6.13 1 6 16a2 2 0 0 0 2 2h15"/><path d="M1 6.13 16 6a2 2 0 0 1 2 2v15"/></svg>',
  shield: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>',
  database: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/><path d="M3 12c0 1.66 4 3 9 3s9-1.34 9-3"/></svg>',
  "align-left": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="17" y1="10" x2="3" y2="10"/><line x1="21" y1="6" x2="3" y2="6"/><line x1="21" y1="14" x2="3" y2="14"/><line x1="17" y1="18" x2="3" y2="18"/></svg>',
  archive: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="21 8 21 21 3 21 3 8"/><rect x="1" y="3" width="22" height="5"/><line x1="10" y1="12" x2="14" y2="12"/></svg>',
  qr: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/><path d="M14 14h3v3h-3z"/><path d="M18 18h3v3h-3z"/><path d="M14 20h2"/></svg>',
  sliders: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="4" y1="21" x2="4" y2="14"/><line x1="4" y1="10" x2="4" y2="3"/><line x1="12" y1="21" x2="12" y2="12"/><line x1="12" y1="8" x2="12" y2="3"/><line x1="20" y1="21" x2="20" y2="16"/><line x1="20" y1="12" x2="20" y2="3"/><line x1="1" y1="14" x2="7" y2="14"/><line x1="9" y1="8" x2="15" y2="8"/><line x1="17" y1="16" x2="23" y2="16"/></svg>',
  camera: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/><circle cx="12" cy="13" r="4"/></svg>',
};

const TOOLS = [
  { id: "merge-pdf", name: "Merge PDF", category: "PDF", description: "Combine multiple PDFs in order right in your browser.", accent: "#E11D48", icon: "layers", accept: ".pdf", min_files: 2, max_files: 30, options: [], run: eng.mergePdfs },
  { id: "split-pdf", name: "Split & Extract PDF", category: "PDF", description: "Split every page into separate PDFs or extract a page range.", accent: "#E11D48", icon: "scissors", accept: ".pdf", min_files: 1, max_files: 1, options: [
    { name: "mode", label: "Mode", type: "select", default: "all", choices: [{ value: "all", label: "Split pages into individual PDFs (ZIP)" }, { value: "extract", label: "Extract selected pages into one PDF" }] },
    { name: "pages", label: "Page Range", type: "text", default: "", placeholder: "e.g. 1-3, 5" },
  ], run: eng.splitPdf },
  { id: "remove-pages", name: "Remove PDF Pages", category: "PDF", description: "Delete unwanted pages from a PDF by page range.", accent: "#E11D48", icon: "trash", accept: ".pdf", min_files: 1, max_files: 1, options: [
    { name: "pages", label: "Pages to Remove", type: "text", default: "1", placeholder: "e.g. 2, 4-5" },
  ], run: eng.removePdfPages },
  { id: "rotate-pdf", name: "Rotate PDF", category: "PDF", description: "Rotate all or selected PDF pages by 90°, 180°, or 270°.", accent: "#E11D48", icon: "rotate", accept: ".pdf", min_files: 1, max_files: 1, options: [
    { name: "angle", label: "Rotation", type: "select", default: "90", choices: [{ value: "90", label: "90° Clockwise" }, { value: "180", label: "180°" }, { value: "270", label: "270°" }] },
    { name: "pages", label: "Pages", type: "text", default: "all", placeholder: "all or 1-3" },
  ], run: eng.rotatePdf },
  { id: "organize-pdf", name: "Organize PDF", category: "PDF", description: "Reorder, duplicate, reverse, or filter odd/even PDF pages.", accent: "#E11D48", icon: "layers", accept: ".pdf", min_files: 1, max_files: 1, options: [
    { name: "mode", label: "Mode", type: "select", default: "custom", choices: [{ value: "custom", label: "Custom Order / Duplicate" }, { value: "reverse", label: "Reverse Order" }, { value: "odd_only", label: "Odd Pages Only" }, { value: "even_only", label: "Even Pages Only" }] },
    { name: "order", label: "Custom Page Sequence", type: "text", default: "1", placeholder: "e.g. 3, 1, 2" },
  ], run: eng.organizePdf },
  { id: "pdf-to-jpg", name: "PDF to JPG / PNG", category: "PDF", description: "Render PDF pages into crisp JPG or PNG images in-browser.", accent: "#F59E0B", icon: "image", accept: ".pdf", min_files: 1, max_files: 1, options: [
    { name: "format", label: "Format", type: "select", default: "jpg", choices: [{ value: "jpg", label: "JPG" }, { value: "png", label: "PNG" }] },
    { name: "dpi", label: "Resolution", type: "select", default: "150", choices: [{ value: "72", label: "72 DPI" }, { value: "150", label: "150 DPI" }, { value: "220", label: "220 DPI" }, { value: "300", label: "300 DPI" }] },
    { name: "pages", label: "Pages", type: "text", default: "all", placeholder: "all or 1-3" },
  ], run: eng.pdfToImages },
  { id: "jpg-to-pdf", name: "Images to PDF", category: "PDF", description: "Combine JPG, PNG, or WebP photos into a clean PDF.", accent: "#F59E0B", icon: "file-plus", accept: ".jpg,.jpeg,.png,.webp", min_files: 1, max_files: 40, options: [
    { name: "page_size", label: "Page Size", type: "select", default: "a4", choices: [{ value: "a4", label: "A4" }, { value: "letter", label: "US Letter" }, { value: "fit", label: "Fit to Image" }] },
    { name: "margin", label: "Margin", type: "select", default: "small", choices: [{ value: "none", label: "None" }, { value: "small", label: "Small" }, { value: "medium", label: "Medium" }] },
  ], run: eng.imagesToPdf },
  { id: "scan-to-pdf", name: "Scan to PDF", category: "PDF", description: "Enhance document photos with scanner contrast into a PDF.", accent: "#EA580C", icon: "camera", accept: ".jpg,.jpeg,.png,.webp", min_files: 1, max_files: 30, options: [
    { name: "style", label: "Scan Filter", type: "select", default: "crisp_color", choices: [{ value: "crisp_color", label: "Crisp Color" }, { value: "grayscale", label: "Grayscale" }, { value: "bw_document", label: "High-Contrast B&W" }] },
    { name: "page_size", label: "Page Size", type: "select", default: "a4", choices: [{ value: "a4", label: "A4" }, { value: "letter", label: "US Letter" }] },
  ], run: eng.scanToPdf },
  { id: "watermark-pdf", name: "Watermark PDF", category: "PDF", description: "Stamp diagonal text watermarks across every page.", accent: "#E11D48", icon: "stamp", accept: ".pdf", min_files: 1, max_files: 1, options: [
    { name: "text", label: "Watermark Text", type: "text", default: "CONFIDENTIAL" },
    { name: "font_size", label: "Font Size", type: "number", default: 42, min: 12, max: 120 },
    { name: "opacity", label: "Opacity (0.1 - 0.9)", type: "number", default: 0.25, min: 0.1, max: 0.9, step: 0.05 },
    { name: "color", label: "Color", type: "color", default: "#64748B" },
  ], run: eng.watermarkPdf },
  { id: "page-numbers", name: "Add Page Numbers", category: "PDF", description: "Stamp page numbers at the top or bottom of every page.", accent: "#E11D48", icon: "hash", accept: ".pdf", min_files: 1, max_files: 1, options: [
    { name: "position", label: "Position", type: "select", default: "bottom-center", choices: [{ value: "bottom-center", label: "Bottom Center" }, { value: "bottom-right", label: "Bottom Right" }, { value: "bottom-left", label: "Bottom Left" }, { value: "top-center", label: "Top Center" }, { value: "top-right", label: "Top Right" }] },
    { name: "format", label: "Format", type: "select", default: "number_of_total", choices: [{ value: "number_of_total", label: "1 / N" }, { value: "page_x_of_y", label: "Page 1 of N" }, { value: "number_only", label: "1, 2, 3..." }] },
    { name: "start_from", label: "Start From", type: "number", default: 1, min: 1, max: 9999 },
  ], run: eng.addPageNumbers },
  { id: "sign-pdf", name: "Sign PDF", category: "PDF", description: "Stamp a signature box with optional date onto PDF pages.", accent: "#1D4ED8", icon: "file-edit", accept: ".pdf", min_files: 1, max_files: 1, options: [
    { name: "signer", label: "Signature Name", type: "text", default: "Authorized Signature" },
    { name: "include_date", label: "Include Date", type: "select", default: "true", choices: [{ value: "true", label: "Yes" }, { value: "false", label: "No" }] },
    { name: "position", label: "Position", type: "select", default: "bottom-right", choices: [{ value: "bottom-right", label: "Bottom Right" }, { value: "bottom-left", label: "Bottom Left" }, { value: "bottom-center", label: "Bottom Center" }, { value: "top-right", label: "Top Right" }] },
    { name: "target_pages", label: "Apply To", type: "select", default: "last", choices: [{ value: "last", label: "Last Page" }, { value: "first", label: "First Page" }, { value: "all", label: "All Pages" }] },
    { name: "color", label: "Ink Color", type: "color", default: "#1E3A8A" },
  ], run: eng.signPdf },
  { id: "flatten-pdf", name: "Flatten & Grayscale PDF", category: "PDF", description: "Flatten pages to non-editable raster or grayscale B&W PDF.", accent: "#475569", icon: "shield", accept: ".pdf", min_files: 1, max_files: 1, options: [
    { name: "mode", label: "Mode", type: "select", default: "rasterize", choices: [{ value: "rasterize", label: "Flatten to Non-Editable Color" }, { value: "grayscale", label: "Grayscale / B&W Print PDF" }] },
    { name: "dpi", label: "DPI", type: "number", default: 140, min: 72, max: 200 },
  ], run: eng.flattenPdf },
  { id: "pdf-metadata", name: "Edit PDF Metadata", category: "PDF", description: "Update Title, Author, Subject & Keywords, or wipe metadata.", accent: "#64748B", icon: "sliders", accept: ".pdf", min_files: 1, max_files: 1, options: [
    { name: "mode", label: "Action", type: "select", default: "set", choices: [{ value: "set", label: "Update Fields" }, { value: "wipe", label: "Wipe All Metadata" }] },
    { name: "title", label: "Title", type: "text", default: "" },
    { name: "author", label: "Author", type: "text", default: "" },
    { name: "subject", label: "Subject", type: "text", default: "" },
    { name: "keywords", label: "Keywords", type: "text", default: "" },
  ], run: eng.editPdfMetadata },
  { id: "extract-pdf-text", name: "Extract PDF Text", category: "PDF", description: "Pull selectable text from PDF pages into TXT or Markdown.", accent: "#E11D48", icon: "file-text", accept: ".pdf", min_files: 1, max_files: 1, options: [
    { name: "format", label: "Format", type: "select", default: "txt", choices: [{ value: "txt", label: "Plain Text (.txt)" }, { value: "md", label: "Markdown (.md)" }] },
    { name: "pages", label: "Pages", type: "text", default: "all", placeholder: "all or 1-3" },
  ], run: eng.extractPdfText },
  { id: "text-to-pdf", name: "Markdown / Text to PDF", category: "PDF", description: "Turn .md/.txt files or pasted notes into a clean PDF.", accent: "#059669", icon: "align-left", accept: ".md,.txt", min_files: 0, max_files: 1, options: [
    { name: "text", label: "Or Paste Markdown / Text", type: "textarea", default: "# Notes\n\n- 100% browser-based\n- Zero server uploads" },
  ], run: eng.textToPdf },

  // --- IMAGE STUDIO ---
  { id: "resize-image", name: "Image Resizer", category: "Image", description: "Resize JPG, PNG, and WebP images by pixels, %, or presets.", accent: "#2563EB", icon: "maximize", accept: ".jpg,.jpeg,.png,.webp", min_files: 1, max_files: 30, options: [
    { name: "mode", label: "Mode", type: "select", default: "dimensions", choices: [{ value: "dimensions", label: "Exact Pixels" }, { value: "percentage", label: "Percentage (%)" }, { value: "preset", label: "Social / HD Preset" }] },
    { name: "width", label: "Width (px)", type: "number", default: 1200, min: 0, max: 8192 },
    { name: "height", label: "Height (px, 0 = auto)", type: "number", default: 0, min: 0, max: 8192 },
    { name: "percent", label: "Scale %", type: "number", default: 50, min: 5, max: 500 },
    { name: "preset", label: "Preset", type: "select", default: "hd_1080p", choices: [{ value: "hd_1080p", label: "Full HD (1920×1080)" }, { value: "square_1080", label: "Square (1080×1080)" }, { value: "story_1080x1920", label: "Story (1080×1920)" }, { value: "thumbnail_640", label: "Thumbnail (640×360)" }] },
    { name: "keep_aspect", label: "Keep Aspect Ratio", type: "select", default: "true", choices: [{ value: "true", label: "Yes" }, { value: "false", label: "No" }] },
  ], run: eng.resizeImages },
  { id: "enlarge-image", name: "Image Enlarger (2×–4×)", category: "Image", description: "Upscale small images 2×–4× with high-quality sharpening.", accent: "#7C3AED", icon: "sparkles", accept: ".jpg,.jpeg,.png,.webp", min_files: 1, max_files: 20, options: [
    { name: "scale", label: "Upscale Factor", type: "select", default: "2", choices: [{ value: "2", label: "2× Enlarge" }, { value: "3", label: "3× Enlarge" }, { value: "4", label: "4× Enlarge" }] },
    { name: "enhance", label: "Sharpening", type: "select", default: "medium", choices: [{ value: "subtle", label: "Subtle" }, { value: "medium", label: "Balanced" }, { value: "crisp", label: "Crisp" }] },
  ], run: eng.enlargeImages },
  { id: "compress-image", name: "Compress Image", category: "Image", description: "Shrink JPG, PNG, and WebP file sizes locally.", accent: "#2563EB", icon: "minimize", accept: ".jpg,.jpeg,.png,.webp", min_files: 1, max_files: 30, options: [
    { name: "quality", label: "Quality (15-95)", type: "number", default: 72, min: 15, max: 95 },
    { name: "format", label: "Output Format", type: "select", default: "keep", choices: [{ value: "keep", label: "Keep Original" }, { value: "webp", label: "WebP (Smallest)" }, { value: "jpg", label: "JPG" }] },
  ], run: eng.compressImages },
  { id: "convert-image", name: "Image Format Converter", category: "Image", description: "Convert batches between JPG, PNG, and WebP.", accent: "#2563EB", icon: "refresh", accept: ".jpg,.jpeg,.png,.webp", min_files: 1, max_files: 30, options: [
    { name: "format", label: "Convert To", type: "select", default: "webp", choices: [{ value: "webp", label: "WebP" }, { value: "png", label: "PNG" }, { value: "jpg", label: "JPG" }] },
    { name: "quality", label: "Quality", type: "number", default: 90, min: 20, max: 98 },
  ], run: eng.convertImages },
  { id: "crop-rotate-image", name: "Crop, Rotate & Flip", category: "Image", description: "Rotate, mirror/flip, or center-crop to social aspect ratios.", accent: "#0EA5E9", icon: "crop", accept: ".jpg,.jpeg,.png,.webp", min_files: 1, max_files: 30, options: [
    { name: "rotate", label: "Rotate", type: "select", default: "0", choices: [{ value: "0", label: "0°" }, { value: "90", label: "90°" }, { value: "180", label: "180°" }, { value: "270", label: "270°" }] },
    { name: "flip", label: "Flip", type: "select", default: "none", choices: [{ value: "none", label: "None" }, { value: "horizontal", label: "Horizontal" }, { value: "vertical", label: "Vertical" }] },
    { name: "aspect", label: "Aspect Crop", type: "select", default: "none", choices: [{ value: "none", label: "Keep Full" }, { value: "1:1", label: "1:1 Square" }, { value: "16:9", label: "16:9" }, { value: "4:3", label: "4:3" }, { value: "4:5", label: "4:5" }, { value: "9:16", label: "9:16" }] },
  ], run: eng.cropRotateImages },
  { id: "watermark-image", name: "Watermark Image", category: "Image", description: "Stamp a text watermark across one or many images.", accent: "#2563EB", icon: "stamp", accept: ".jpg,.jpeg,.png,.webp", min_files: 1, max_files: 20, options: [
    { name: "text", label: "Watermark Text", type: "text", default: "© FileForge" },
    { name: "position", label: "Position", type: "select", default: "bottom-right", choices: [{ value: "bottom-right", label: "Bottom Right" }, { value: "bottom-left", label: "Bottom Left" }, { value: "top-right", label: "Top Right" }, { value: "top-left", label: "Top Left" }, { value: "center", label: "Center" }] },
    { name: "opacity", label: "Opacity", type: "number", default: 0.55, min: 0.1, max: 1.0, step: 0.05 },
  ], run: eng.watermarkImages },
  { id: "strip-exif", name: "Strip Photo Metadata", category: "Image", description: "Remove EXIF camera & GPS metadata by clean re-encoding.", accent: "#0EA5E9", icon: "shield", accept: ".jpg,.jpeg,.png,.webp", min_files: 1, max_files: 30, options: [], run: eng.stripExifImages },
  { id: "merge-images", name: "Photo Collage / Merge", category: "Image", description: "Combine images into a vertical strip, horizontal strip, or grid.", accent: "#7C3AED", icon: "image", accept: ".jpg,.jpeg,.png,.webp", min_files: 2, max_files: 20, options: [
    { name: "layout", label: "Layout", type: "select", default: "vertical", choices: [{ value: "vertical", label: "Vertical Strip" }, { value: "horizontal", label: "Horizontal Strip" }, { value: "grid_2col", label: "2-Column Grid" }] },
    { name: "gap", label: "Gap (px)", type: "number", default: 12, min: 0, max: 80 },
    { name: "format", label: "Format", type: "select", default: "png", choices: [{ value: "png", label: "PNG" }, { value: "jpg", label: "JPG" }, { value: "webp", label: "WebP" }] },
    { name: "bg_color", label: "Background", type: "color", default: "#FFFFFF" },
  ], run: eng.mergeImages },
  { id: "filter-image", name: "Image Filters & Enhance", category: "Image", description: "Apply Auto-Contrast, Grayscale, Sepia, Sharpen, Blur, or Invert.", accent: "#0EA5E9", icon: "sliders", accept: ".jpg,.jpeg,.png,.webp", min_files: 1, max_files: 30, options: [
    { name: "effect", label: "Filter", type: "select", default: "autocontrast", choices: [{ value: "autocontrast", label: "Auto-Contrast" }, { value: "grayscale", label: "Grayscale" }, { value: "sepia", label: "Sepia" }, { value: "sharpen", label: "Sharpen" }, { value: "brighten", label: "Brighten" }, { value: "blur", label: "Blur" }, { value: "invert", label: "Invert" }] },
  ], run: eng.filterImages },

  // --- OFFICE & DATA + UTILITIES ---
  { id: "spreadsheet-convert", name: "Excel ↔ CSV ↔ JSON", category: "Office & Data", description: "Convert Excel (.xlsx), CSV, and JSON locally via SheetJS.", accent: "#10B981", icon: "database", accept: ".xlsx,.csv,.json", min_files: 1, max_files: 1, options: [
    { name: "format", label: "Convert To", type: "select", default: "csv", choices: [{ value: "csv", label: "CSV (.csv)" }, { value: "json", label: "JSON (.json)" }, { value: "xlsx", label: "Excel (.xlsx)" }] },
  ], run: eng.spreadsheetConvert },
  { id: "create-zip", name: "Batch ZIP Maker", category: "Utilities", description: "Bundle multiple files into one deflated ZIP archive.", accent: "#6366F1", icon: "archive", accept: "*", min_files: 1, max_files: 50, options: [
    { name: "archive_name", label: "Archive Name", type: "text", default: "fileforge_bundle" },
  ], run: eng.createZip },
  { id: "qr-generator", name: "QR Code Generator", category: "Utilities", description: "Generate custom-colored PNG QR codes for URLs or text.", accent: "#6366F1", icon: "qr", accept: "", min_files: 0, max_files: 0, options: [
    { name: "content", label: "URL or Text", type: "text", default: "https://example.com" },
    { name: "box_size", label: "Scale (4-24)", type: "number", default: 10, min: 4, max: 24 },
    { name: "fg_color", label: "QR Color", type: "color", default: "#111827" },
    { name: "bg_color", label: "Background", type: "color", default: "#FFFFFF" },
  ], run: eng.generateQrCode },
];

const CATEGORIES = ["All", "PDF", "Image", "Office & Data", "Utilities"];

const state = {
  activeCategory: "All",
  searchQuery: "",
  activeTool: null,
  files: [],
  lastBlobUrl: null,
};

const els = {
  catalogView: document.getElementById("catalog-view"),
  workspaceView: document.getElementById("workspace-view"),
  categoryTabs: document.getElementById("category-tabs"),
  toolsGrid: document.getElementById("tools-grid"),
  emptySearch: document.getElementById("empty-search"),
  toolSearch: document.getElementById("tool-search"),
  brandHome: document.getElementById("brand-home"),
  backToCatalog: document.getElementById("back-to-catalog"),
  workspaceTitleBlock: document.getElementById("workspace-title-block"),
  dropzone: document.getElementById("dropzone"),
  dropzoneHeading: document.getElementById("dropzone-heading"),
  dropzoneSub: document.getElementById("dropzone-sub"),
  dropzoneAccept: document.getElementById("dropzone-accept"),
  fileInput: document.getElementById("file-input"),
  fileQueueCard: document.getElementById("file-queue-card"),
  fileCount: document.getElementById("file-count"),
  fileList: document.getElementById("file-list"),
  clearFiles: document.getElementById("clear-files"),
  noUploadBanner: document.getElementById("no-upload-banner"),
  optionsForm: document.getElementById("options-form"),
  errorBox: document.getElementById("error-box"),
  runBtn: document.getElementById("run-btn"),
  runBtnLabel: document.getElementById("run-btn-label"),
  resultCard: document.getElementById("result-card"),
  resultFilename: document.getElementById("result-filename"),
  resultStats: document.getElementById("result-stats"),
  resultPreview: document.getElementById("result-preview"),
  resultDownload: document.getElementById("result-download"),
  footerCount: document.getElementById("footer-count"),
};

function formatBytes(bytes) {
  if (!Number.isFinite(bytes) || bytes < 0) return "";
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function renderCategoryTabs() {
  els.categoryTabs.innerHTML = "";
  for (const cat of CATEGORIES) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = `tab-btn${state.activeCategory === cat ? " active" : ""}`;
    btn.textContent = cat;
    btn.addEventListener("click", () => {
      state.activeCategory = cat;
      if (!els.workspaceView.classList.contains("hidden")) showCatalog();
      renderCategoryTabs();
      renderCatalog();
    });
    els.categoryTabs.appendChild(btn);
  }
}

function renderCatalog() {
  const q = state.searchQuery.trim().toLowerCase();
  const filtered = TOOLS.filter((t) => {
    if (state.activeCategory !== "All" && t.category !== state.activeCategory) return false;
    if (!q) return true;
    return (
      t.name.toLowerCase().includes(q) ||
      t.description.toLowerCase().includes(q) ||
      t.category.toLowerCase().includes(q) ||
      t.id.toLowerCase().includes(q)
    );
  });
  els.toolsGrid.innerHTML = "";
  els.emptySearch.classList.toggle("hidden", filtered.length > 0);

  for (const tool of filtered) {
    const card = document.createElement("button");
    card.type = "button";
    card.className = "tool-card";
    card.innerHTML = `
      <div class="tool-card-top">
        <span class="tool-icon" style="background:${tool.accent}">${ICONS[tool.icon] || ICONS.layers}</span>
        <span class="tool-cat">${tool.category}</span>
      </div>
      <h3>${tool.name}</h3>
      <p>${tool.description}</p>
    `;
    card.addEventListener("click", () => openTool(tool));
    els.toolsGrid.appendChild(card);
  }
}

function showCatalog() {
  state.activeTool = null;
  els.workspaceView.classList.add("hidden");
  els.catalogView.classList.remove("hidden");
}

function openTool(tool) {
  state.activeTool = tool;
  state.files = [];
  clearResult();
  hideError();
  els.catalogView.classList.add("hidden");
  els.workspaceView.classList.remove("hidden");
  els.workspaceTitleBlock.innerHTML = `
    <span class="tool-icon" style="background:${tool.accent}">${ICONS[tool.icon] || ICONS.layers}</span>
    <div><h2>${tool.name}</h2><p>${tool.description}</p></div>
  `;
  const acceptsFiles = tool.max_files !== 0;
  els.dropzone.classList.toggle("hidden", !acceptsFiles);
  els.noUploadBanner.classList.toggle("hidden", acceptsFiles);
  if (acceptsFiles) {
    els.fileInput.value = "";
    els.fileInput.accept = tool.accept === "*" ? "" : tool.accept;
    els.fileInput.multiple = tool.max_files > 1;
    els.dropzoneHeading.textContent = tool.max_files === 1 ? "Drop 1 file here" : `Drop up to ${tool.max_files} files here`;
    els.dropzoneSub.textContent = tool.min_files === 0 ? "Optional: upload a file or paste text on the right" : "Processed locally in your browser";
    els.dropzoneAccept.textContent = tool.accept === "*" ? "Accepts: Any file" : `Accepts: ${tool.accept}`;
  }
  els.runBtnLabel.textContent = `Run ${tool.name}`;
  renderFileList();
  renderOptionsForm(tool);
  window.scrollTo({ top: 0, behavior: "smooth" });
}

function renderOptionsForm(tool) {
  els.optionsForm.innerHTML = "";
  if (!tool.options.length) {
    els.optionsForm.innerHTML = '<p class="no-options-note">No extra settings needed. Select your file(s) and click Run.</p>';
    return;
  }
  for (const opt of tool.options) {
    const wrap = document.createElement("div");
    wrap.className = "field";
    const label = document.createElement("label");
    label.setAttribute("for", `opt-${opt.name}`);
    label.textContent = opt.label;
    wrap.appendChild(label);

    let control;
    if (opt.type === "select") {
      control = document.createElement("select");
      for (const ch of opt.choices || []) {
        const o = document.createElement("option");
        o.value = ch.value;
        o.textContent = ch.label;
        if (String(opt.default) === String(ch.value)) o.selected = true;
        control.appendChild(o);
      }
    } else if (opt.type === "textarea") {
      control = document.createElement("textarea");
      control.value = opt.default ?? "";
    } else {
      control = document.createElement("input");
      control.type = opt.type || "text";
      control.value = opt.default ?? "";
      if (opt.placeholder) control.placeholder = opt.placeholder;
      if (opt.min !== undefined) control.min = opt.min;
      if (opt.max !== undefined) control.max = opt.max;
      if (opt.step !== undefined) control.step = opt.step;
    }
    control.id = `opt-${opt.name}`;
    control.name = opt.name;
    wrap.appendChild(control);
    els.optionsForm.appendChild(wrap);
  }
}

function addFiles(list) {
  if (!state.activeTool) return;
  const incoming = Array.from(list || []);
  if (!incoming.length) return;
  state.files = state.activeTool.max_files === 1 ? [incoming[0]] : [...state.files, ...incoming].slice(0, state.activeTool.max_files);
  hideError();
  renderFileList();
}

function renderFileList() {
  const count = state.files.length;
  els.fileCount.textContent = String(count);
  els.fileQueueCard.classList.toggle("hidden", count === 0);
  els.fileList.innerHTML = "";
  state.files.forEach((file, idx) => {
    const li = document.createElement("li");
    li.className = "file-item";
    li.innerHTML = `<div class="file-meta"><span class="file-name">${escapeHtml(file.name)}</span><span class="file-size">${formatBytes(file.size)}</span></div>`;
    const actions = document.createElement("div");
    actions.className = "file-actions";
    if (count > 1) {
      const up = document.createElement("button");
      up.type = "button";
      up.className = "icon-btn";
      up.textContent = "↑";
      up.disabled = idx === 0;
      up.onclick = () => { [state.files[idx - 1], state.files[idx]] = [state.files[idx], state.files[idx - 1]]; renderFileList(); };
      const down = document.createElement("button");
      down.type = "button";
      down.className = "icon-btn";
      down.textContent = "↓";
      down.disabled = idx === count - 1;
      down.onclick = () => { [state.files[idx + 1], state.files[idx]] = [state.files[idx], state.files[idx + 1]]; renderFileList(); };
      actions.append(up, down);
    }
    const del = document.createElement("button");
    del.type = "button";
    del.className = "icon-btn";
    del.textContent = "✕";
    del.onclick = () => { state.files.splice(idx, 1); renderFileList(); };
    actions.appendChild(del);
    li.appendChild(actions);
    els.fileList.appendChild(li);
  });
}

function showError(msg) { els.errorBox.textContent = msg; els.errorBox.classList.remove("hidden"); }
function hideError() { els.errorBox.textContent = ""; els.errorBox.classList.add("hidden"); }
function clearResult() {
  if (state.lastBlobUrl) { URL.revokeObjectURL(state.lastBlobUrl); state.lastBlobUrl = null; }
  els.resultCard.classList.add("hidden");
  els.resultPreview.classList.add("hidden");
  els.resultPreview.innerHTML = "";
}

async function runActiveTool() {
  const tool = state.activeTool;
  if (!tool) return;
  hideError();
  clearResult();
  if (state.files.length < tool.min_files) {
    showError(`Please select at least ${tool.min_files} file(s) for ${tool.name}.`);
    return;
  }
  const opts = {};
  for (const el of els.optionsForm.querySelectorAll("input, select, textarea")) {
    opts[el.name] = el.value;
  }
  els.runBtn.disabled = true;
  els.runBtnLabel.textContent = "Processing in browser...";
  try {
    const { blob, filename, details } = await tool.run(state.files, opts);
    const url = URL.createObjectURL(blob);
    state.lastBlobUrl = url;
    els.resultFilename.textContent = filename;
    els.resultDownload.href = url;
    els.resultDownload.download = filename;
    const pills = [`Size: ${formatBytes(blob.size)}`];
    for (const [k, v] of Object.entries(details || {})) {
      pills.push(`${k.replace(/_/g, " ")}: ${v}`);
    }
    els.resultStats.innerHTML = pills.map((p) => `<span class="stat-pill">${escapeHtml(p)}</span>`).join("");
    if (blob.type.startsWith("image/")) {
      els.resultPreview.innerHTML = `<img src="${url}" alt="${escapeHtml(filename)}" />`;
      els.resultPreview.classList.remove("hidden");
    }
    els.resultCard.classList.remove("hidden");
    els.resultDownload.click();
  } catch (err) {
    showError(err?.message || "Processing failed.");
  } finally {
    els.runBtn.disabled = false;
    els.runBtnLabel.textContent = `Run ${tool.name}`;
  }
}

els.toolSearch.addEventListener("input", (e) => {
  state.searchQuery = e.target.value;
  if (!els.workspaceView.classList.contains("hidden")) showCatalog();
  renderCatalog();
});
els.brandHome.addEventListener("click", showCatalog);
els.backToCatalog.addEventListener("click", showCatalog);
els.dropzone.addEventListener("click", () => els.fileInput.click());
els.dropzone.addEventListener("keydown", (e) => {
  if (e.key === "Enter" || e.key === " ") { e.preventDefault(); els.fileInput.click(); }
});
els.fileInput.addEventListener("change", (e) => addFiles(e.target.files));
els.dropzone.addEventListener("dragover", (e) => { e.preventDefault(); els.dropzone.classList.add("dragover"); });
els.dropzone.addEventListener("dragleave", () => els.dropzone.classList.remove("dragover"));
els.dropzone.addEventListener("drop", (e) => { e.preventDefault(); els.dropzone.classList.remove("dragover"); addFiles(e.dataTransfer.files); });
els.clearFiles.addEventListener("click", () => { state.files = []; renderFileList(); });
els.runBtn.addEventListener("click", runActiveTool);

els.footerCount.textContent = `${TOOLS.length} client-side tools ready`;
renderCategoryTabs();
renderCatalog();
