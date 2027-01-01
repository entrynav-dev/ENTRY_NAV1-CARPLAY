#!/usr/bin/env python3
"""EntryNav 1 CarPlay Installer - Start und lokale Web-Oberflaeche.

Startet einen HTTP-Server nur auf localhost (oder mit --lan im LAN mit Token)
und oeffnet die Oberflaeche im Browser. Die eigentliche Arbeit macht core.py.
"""

from __future__ import annotations

import argparse
import json
import os
import runpy
import secrets
import sys
import tempfile
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, Optional
from urllib.parse import parse_qs, urlparse

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import core  # noqa: E402


def _json_bytes(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=True).encode("utf-8")


class Handler(BaseHTTPRequestHandler):
    app: core.App = None  # type: ignore[assignment]
    token: str = ""
    web_dir: Path = HERE / "web"

    def log_message(self, fmt: str, *args: Any) -> None:
        return

    def _send(self, status: int, body: bytes, content_type: str = "application/json", extra: Optional[Dict[str, str]] = None) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        if extra:
            for key, value in extra.items():
                self.send_header(key, value)
        self.end_headers()
        self.wfile.write(body)

    def _send_json(self, status: int, value: Any) -> None:
        self._send(status, _json_bytes(value))

    def _authorized(self, query: Dict[str, list]) -> bool:
        if not self.token:
            return True
        supplied = self.headers.get("X-F31-Token", "")
        if not supplied:
            supplied = (query.get("token") or [""])[0]
        return secrets.compare_digest(supplied, self.token)

    def _error(self, status: int, message: str) -> None:
        self._send_json(status, {"ok": False, "error": message})

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        query = parse_qs(parsed.query)
        if parsed.path in ("/", "/index.html"):
            if not self._authorized(query):
                self._send(403, b"F31-Token fehlt oder ist falsch.\n", "text/plain; charset=utf-8")
                return
            try:
                page = (self.web_dir / "index.html").read_bytes()
            except OSError:
                self._error(500, "web/index.html is missing")
                return
            self._send(200, page, "text/html; charset=utf-8")
            return
        if parsed.path == "/api/health":
            self._send_json(200, {"ok": True, "version": core.APP_VERSION,
                                  "variant": core.build_variant_info()["variant"]})
            return
        if parsed.path == "/api/state":
            if not self._authorized(query):
                self._error(401, "Token missing")
                return
            self._send_json(200, self.app.snapshot())
            return
        if parsed.path == "/api/knowledge":
            if not self._authorized(query):
                self._error(401, "Token missing")
                return
            self._send_json(200, self.app.knowledge_list())
            return
        if parsed.path == "/api/doc":
            if not self._authorized(query):
                self._error(401, "Token missing")
                return
            name = (query.get("file") or [""])[0]
            try:
                self._send_json(200, self.app.read_doc(name))
            except core.InstallerError as exc:
                self._error(404, str(exc))
            return
        if parsed.path == "/favicon.ico":
            self._send(204, b"", "image/x-icon")
            return
        self._error(404, "Not found")

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path not in ("/api/action", "/api/interface", "/api/one_port"):
            self._error(404, "Not found")
            return
        query = parse_qs(parsed.query)
        if not self._authorized(query):
            self._error(401, "Token missing or invalid")
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = 0
        if length > 65536:
            self._error(413, "Request too large")
            return
        raw = self.rfile.read(length) if length else b"{}"
        try:
            body = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError):
            self._error(400, "Cannot parse JSON")
            return
        if not isinstance(body, dict):
            self._error(400, "JSON must be an object")
            return
        if parsed.path == "/api/interface":
            name = str(body.get("name", ""))
            try:
                self.app.set_interface(name)
            except core.InstallerError as exc:
                self._error(400, str(exc))
                return
            self._send_json(200, {"ok": True, "state": self.app.snapshot()})
            return
        if parsed.path == "/api/one_port":
            enabled = body.get("enabled")
            if not isinstance(enabled, bool):
                self._error(400, "enabled must be true or false")
                return
            try:
                self.app.set_one_port(enabled)
            except core.InstallerError as exc:
                self._error(400, str(exc))
                return
            self._send_json(200, {"ok": True, "state": self.app.snapshot()})
            return
        action = str(body.get("action", ""))
        params: Dict[str, Any] = {}
        if "password" in body and isinstance(body["password"], str):
            params["password"] = body["password"]
        if "path" in body and isinstance(body["path"], str):
            params["path"] = body["path"][:4096]
        if "mode" in body and isinstance(body["mode"], str):
            params["mode"] = body["mode"][:32]
        try:
            started = self.app.start_action(action, params)
        except core.InstallerError as exc:
            self._error(400, str(exc))
            return
        if not started:
            self._error(409, "A task is already running")
            return
        self._send_json(202, {"ok": True, "state": self.app.snapshot()})


def parse_args(argv: Optional[list] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="EntryNav1-CarPlay-Installer",
        description="CarPlay installer for EntryNav 1 (HU_ENTRYNAV) with a local web interface.",
        epilog="Example: python3 f31_carplay_installer.py --demo",
    )
    parser.add_argument(
        "--version",
        action="version",
        version="EntryNav 1 CarPlay Installer %s (%s)"
                % (core.APP_VERSION, core.build_variant_info()["label"]),
    )
    parser.add_argument("--host", default="127.0.0.1", help="Bind address (default: localhost only)")
    parser.add_argument("--lan", action="store_true", help="Expose on the LAN (bind 0.0.0.0, token required)")
    parser.add_argument("--port", type=int, default=8765, help="Port (default 8765; 0 = choose a free port)")
    parser.add_argument("--no-browser", action="store_true", help="Do not open the browser automatically")
    parser.add_argument("--demo", action="store_true", help="Demo mode without changing the car or laptop")
    parser.add_argument("--data-dir", default="", help="Data folder for keys, backups and logs")
    parser.add_argument("--payload-dir", default="", help="Folder containing manifest.json and payload")
    parser.add_argument("--docs-dir", default="", help="Folder of the Markdown knowledge base")
    parser.add_argument("--hu-ip", default=core.HU_IP, help="Headunit IP (default 192.0.2.2)")
    parser.add_argument("--ssh-port", type=int, default=22, help="Headunit SSH port (default 22)")
    parser.add_argument("--self-test", action="store_true", help="Check embedded assets and the FLIC builder, then exit")
    return parser.parse_args(argv)


def _run_internal_script(argv: list) -> bool:
    """Run an embedded helper script when the frozen EXE is used as its interpreter."""
    if len(argv) < 3 or argv[0] != "--internal-script":
        return False
    target = Path(argv[1])
    if not target.is_file():
        print("Internal script not found: %s" % target, file=sys.stderr)
        raise SystemExit(2)
    sys.argv = [str(target)] + list(argv[2:])
    runpy.run_path(str(target), run_name="__main__")
    return True


def main(argv: Optional[list] = None) -> int:
    raw_args = list(sys.argv[1:] if argv is None else argv)
    if _run_internal_script(raw_args):
        return 0
    args = parse_args(raw_args)
    if args.self_test:
        errors = []
        def find_asset(rel: str) -> Optional[Path]:
            for base in (HERE, HERE.parent):
                candidate = base / rel
                if candidate.is_file():
                    return candidate
            return None
        for rel in ("web/index.html", "payload/manifest.json",
                    "exploit/flic_stock/build_usb_payload.py", "exploit/flic_stock/bootstrap.sh",
                    "exploit/flic_stock/root_stage.sh", "exploit/flic_stock/recovery/id_rsa.pub"):
            if find_asset(rel) is None:
                errors.append("missing " + rel)
        if find_asset("exploit/flic_stock/vmostAuxInUSB") is None and find_asset(
                "extract/afs_root/1410191851/app_fs/media/bin/vmostAuxInUSB") is None:
            errors.append("missing exploit/flic_stock/vmostAuxInUSB")
        if os.name == "nt" and not (HERE / "windows" / "openssh" / "ssh.exe").is_file():
            errors.append("missing windows/openssh/ssh.exe")
        flic_info = ""
        try:
            import flic as flicmod
            pub_path = find_asset("exploit/flic_stock/recovery/id_rsa.pub")
            if pub_path is not None:
                with tempfile.TemporaryDirectory(prefix="f31-self-test-") as tmp:
                    prepared = flicmod.prepare(Path(tmp), pub_path.read_text(encoding="utf-8").strip(), filename="p.mp4")
                    flic_info = "flic=%d bytes" % prepared.size
                    if prepared.size <= 4096:
                        errors.append("FLIC payload too small")
        except Exception as exc:
            errors.append("FLIC builder failed: %s" % exc)
        hutr_info = ""
        try:
            import hutr as hutrmod
            if hutrmod.empty_state().get("status") != "idle":
                errors.append("HUTR helper returned an unexpected empty state")
            else:
                hutr_info = "hutr=ok"
        except Exception as exc:
            errors.append("HUTR helper failed: %s" % exc)
        coding_info = ""
        try:
            import coding as codingmod
            if codingmod.empty_state().get("status") != "idle":
                errors.append("Coding helper returned an unexpected empty state")
            keys = codingmod.key_status()
            if keys.get("available"):
                coding_info = "coding=keys"
            else:
                coding_info = "coding=no-keys"
                if getattr(sys, "frozen", False):
                    errors.append("Coding keys missing in frozen EXE: %s" % (keys.get("error") or "unknown"))
        except Exception as exc:
            errors.append("Coding helper failed: %s" % exc)
        if errors:
            for item in errors:
                print("SELF-TEST FAIL: " + item, file=sys.stderr)
            return 1
        variant_item = "variant=" + core.build_variant_info()["variant"]
        print("SELF-TEST OK: %s" % ", ".join(item for item in (flic_info, hutr_info, coding_info, variant_item) if item))
        return 0
    if args.lan:
        args.host = "0.0.0.0"
    bind_host = args.host
    payload_dir = Path(args.payload_dir) if args.payload_dir else HERE / "payload"
    if args.data_dir:
        data_dir = Path(args.data_dir)
    elif args.demo:
        data_dir = Path(tempfile.mkdtemp(prefix="f31-carplay-demo-"))
    else:
        data_dir = Path(os.environ.get("F31_INSTALLER_DATA", str(Path.home() / ".f31-carplay-installer")))
    docs_dir = Path(args.docs_dir) if args.docs_dir else None
    web_dir = HERE / "web"
    if not (web_dir / "index.html").is_file():
        print("Error: web/index.html is missing", file=sys.stderr)
        return 2
    try:
        app = core.App(
            payload_dir=payload_dir,
            data_dir=data_dir,
            knowledge_dir=docs_dir,
            host=args.hu_ip,
            port=args.ssh_port,
            demo=args.demo,
        )
    except Exception as exc:
        print("Start failed: %s" % exc, file=sys.stderr)
        return 2
    token = ""
    if bind_host not in ("127.0.0.1", "localhost", "::1"):
        token = secrets.token_urlsafe(18)
    Handler.app = app
    Handler.token = token
    Handler.web_dir = web_dir
    port = args.port
    server = None
    attempts = [0] if args.port == 0 else list(range(args.port, args.port + 20))
    for candidate in attempts:
        try:
            server = ThreadingHTTPServer((bind_host, candidate), Handler)
            server.daemon_threads = True
            break
        except OSError:
            continue
    if server is None:
        print("No free port found starting at %d" % args.port, file=sys.stderr)
        return 2
    actual_port = server.server_address[1]
    app.state["host"]["port"] = actual_port
    app.state["host"]["token_required"] = bool(token)
    local_url = "http://127.0.0.1:%d/" % actual_port
    if token:
        local_url += "?token=" + token
    lan_ip = app.state.get("host", {}).get("lan_ip", "") if not args.demo else "198.51.100.50"
    lan_url = ""
    if token and lan_ip:
        lan_url = "http://%s:%d/?token=%s" % (lan_ip, actual_port, token)
    print(
        "EntryNav 1 CarPlay Installer %s (%s)%s"
        % (core.APP_VERSION, core.build_variant_info()["label"], " - DEMO" if args.demo else ""),
        flush=True,
    )
    print("Interface: %s" % local_url, flush=True)
    if lan_url:
        print("On LAN:    %s" % lan_url, flush=True)
    print("Press Ctrl+C to stop.", flush=True)
    if not args.no_browser:
        try:
            webbrowser.open(local_url)
        except Exception:
            pass
    try:
        server.serve_forever(poll_interval=0.2)
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        server.server_close()
        if args.demo and not args.data_dir:
            import shutil
            shutil.rmtree(data_dir, ignore_errors=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
