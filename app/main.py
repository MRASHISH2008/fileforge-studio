"""FastAPI entry point for FileForge Studio."""

from __future__ import annotations

import json
import sys
import urllib.parse
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles

from .engines.common import UploadedItem
from .registry import TOOL_MAP, TOOLS

BASE_DIR = (
    Path(getattr(sys, "_MEIPASS"))
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS")
    else Path(__file__).resolve().parent.parent
)
STATIC_DIR = BASE_DIR / "static"

MAX_FILE_BYTES = 60 * 1024 * 1024  # 60 MB per file safety limit

app = FastAPI(
    title="FileForge Studio",
    description="All-in-one PDF, Image, Office & File Utility Studio",
    version="1.0.0",
)

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/", include_in_schema=False)
async def serve_index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/health")
async def health() -> dict[str, Any]:
    return {"status": "ok", "tools_count": len(TOOLS)}


@app.get("/api/tools")
async def list_tools() -> dict[str, Any]:
    categories: list[str] = []
    for t in TOOLS:
        if t.category not in categories:
            categories.append(t.category)
    return {
        "categories": categories,
        "tools": [t.to_public_dict() for t in TOOLS],
    }


@app.post("/api/process/{tool_id}")
async def process_tool(
    tool_id: str,
    files: list[UploadFile] = File(default=[]),
    options: str = Form(default="{}"),
) -> Response:
    tool = TOOL_MAP.get(tool_id)
    if not tool:
        raise HTTPException(status_code=404, detail=f"Unknown tool '{tool_id}'.")

    try:
        parsed_opts = json.loads(options or "{}")
        if not isinstance(parsed_opts, dict):
            raise ValueError("Options payload must be a JSON object.")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Invalid options JSON: {exc}") from exc

    if len(files) < tool.min_files:
        raise HTTPException(
            status_code=400,
            detail=f"{tool.name} requires at least {tool.min_files} file(s).",
        )
    if tool.max_files >= 0 and len(files) > tool.max_files:
        raise HTTPException(
            status_code=400,
            detail=f"{tool.name} accepts at most {tool.max_files} file(s).",
        )

    items: list[UploadedItem] = []
    for upload in files:
        raw = await upload.read()
        if len(raw) > MAX_FILE_BYTES:
            raise HTTPException(
                status_code=413,
                detail=f"'{upload.filename}' exceeds the 60 MB per-file limit.",
            )
        items.append(UploadedItem(filename=upload.filename or "file", data=raw))

    try:
        result = tool.runner(items, parsed_opts)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500, detail=f"Processing failed: {exc}"
        ) from exc

    encoded_name = urllib.parse.quote(result.filename)
    headers = {
        "Content-Disposition": f"attachment; filename=\"{result.filename}\"; filename*=UTF-8''{encoded_name}",
        "X-FileForge-Details": json.dumps(result.details),
    }
    return Response(content=result.data, media_type=result.media_type, headers=headers)
