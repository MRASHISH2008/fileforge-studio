"""Standalone desktop app launcher for FileForge Studio (native Edge WebView2 window)."""

from __future__ import annotations

import argparse
import base64
import os
import socket
import sys
import threading
import time
import webbrowser
from pathlib import Path

import uvicorn

from app.main import app


def _ensure_stdio() -> None:
    """Prevent uvicorn/click crashes and capture startup errors when --noconsole is enabled."""
    log_dir = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "FileForgeStudio"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_path = log_dir / "launcher.log"
    if sys.stdout is None:
        sys.stdout = open(log_path, "a", encoding="utf-8", buffering=1)
    if sys.stderr is None:
        sys.stderr = sys.stdout


def _pick_port(preferred: int = 8000) -> int:
    for candidate in [preferred, *range(preferred + 1, preferred + 30)]:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            if sock.connect_ex(("127.0.0.1", candidate)) != 0:
                return candidate
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _wait_for_server(host: str, port: int, timeout: float = 12.0) -> bool:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            if sock.connect_ex((host, port)) == 0:
                return True
        time.sleep(0.1)
    return False


class DesktopBridge:
    """JS-to-Python bridge exposed inside the pywebview desktop window."""

    def __init__(self) -> None:
        self._window = None
        self._last_dir = str(Path.home() / "Downloads")
        if not Path(self._last_dir).exists():
            self._last_dir = str(Path.home())

    def attach_window(self, window) -> None:
        self._window = window

    def save_file(self, filename: str, base64_data: str) -> dict[str, object]:
        import webview

        if self._window is None:
            return {"saved": False, "reason": "No active window."}

        dialog_type = getattr(webview, "FileDialog", None)
        save_flag = dialog_type.SAVE if dialog_type else webview.SAVE_DIALOG
        result = self._window.create_file_dialog(
            save_flag,
            directory=self._last_dir,
            save_filename=filename or "output",
        )
        if not result:
            return {"saved": False, "cancelled": True}

        target_path = Path(result[0] if isinstance(result, (list, tuple)) else result)
        raw = base64.b64decode(base64_data)
        target_path.write_bytes(raw)
        self._last_dir = str(target_path.parent)
        return {"saved": True, "path": str(target_path)}


def main() -> None:
    _ensure_stdio()

    parser = argparse.ArgumentParser(description="FileForge Studio Desktop App")
    parser.add_argument("--port", type=int, default=8000, help="Preferred local port")
    parser.add_argument("--browser", action="store_true", help="Open in external web browser instead of app window")
    parser.add_argument("--headless", action="store_true", help="Run local API server only without opening any UI")
    args = parser.parse_args()

    host = "127.0.0.1"
    port = _pick_port(args.port)
    url = f"http://{host}:{port}"

    config = uvicorn.Config(
        app,
        host=host,
        port=port,
        log_config=None,
        access_log=False,
    )
    server = uvicorn.Server(config)

    if args.headless or args.browser:
        if args.browser:
            threading.Thread(
                target=lambda: _wait_for_server(host, port) and webbrowser.open(url),
                daemon=True,
            ).start()
        server.run()
        return

    server_thread = threading.Thread(target=server.run, daemon=True)
    server_thread.start()
    _wait_for_server(host, port)

    import webview

    bridge = DesktopBridge()
    window = webview.create_window(
        "FileForge Studio — All-in-One File Suite",
        f"{url}/?desktop=1",
        js_api=bridge,
        width=1280,
        height=840,
        min_size=(920, 640),
        background_color="#0F172A",
    )
    bridge.attach_window(window)

    try:
        try:
            webview.start(gui="edgechromium")
        except Exception as exc:
            print(f"[FileForge] edgechromium start failed: {exc}", file=sys.stderr)
            webview.start()
    except Exception as exc:
        import traceback

        traceback.print_exc()
        print(f"[FileForge] Desktop window failed ({exc}), falling back to browser.", file=sys.stderr)
        webbrowser.open(url)
        server_thread.join()
    finally:
        server.should_exit = True
        server_thread.join(timeout=2.0)


if __name__ == "__main__":
    main()
