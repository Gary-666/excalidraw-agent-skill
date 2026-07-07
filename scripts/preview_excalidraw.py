#!/usr/bin/env python3
"""Serve a live browser preview for a local .excalidraw file."""

from __future__ import annotations

import argparse
import json
import mimetypes
import socketserver
import sys
import textwrap
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import parse_qs, urlparse


HTML = """<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Excalidraw Preview</title>
    <link rel="stylesheet" href="https://esm.sh/@excalidraw/excalidraw@0.18.0/index.css" />
    <style>
      html,
      body,
      #root {
        width: 100%;
        height: 100%;
        margin: 0;
      }
      body {
        font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        background: #f8fafc;
      }
      .shell {
        display: grid;
        grid-template-rows: 40px 1fr;
        width: 100%;
        height: 100%;
      }
      .bar {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 0 14px;
        color: #1f2937;
        background: #ffffff;
        border-bottom: 1px solid #d7dde5;
        font-size: 13px;
      }
      .file {
        min-width: 0;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
        font-weight: 600;
      }
      .status {
        margin-left: auto;
        color: #64748b;
        white-space: nowrap;
      }
      .error {
        color: #b42318;
      }
      .canvas {
        min-height: 0;
      }
      .fallback {
        box-sizing: border-box;
        max-width: 760px;
        margin: 48px auto;
        padding: 18px 20px;
        border: 1px solid #d7dde5;
        border-radius: 8px;
        background: #ffffff;
        color: #1f2937;
        line-height: 1.5;
      }
      .fallback code {
        background: #f1f5f9;
        border-radius: 4px;
        padding: 2px 5px;
      }
    </style>
    <script type="importmap">
      {
        "imports": {
          "react": "https://esm.sh/react@18.2.0",
          "react-dom/client": "https://esm.sh/react-dom@18.2.0/client",
          "@excalidraw/excalidraw": "https://esm.sh/@excalidraw/excalidraw@0.18.0?external=react,react-dom"
        }
      }
    </script>
  </head>
  <body>
    <div id="root">
      <div class="fallback">
        Loading Excalidraw preview. If this never finishes, the browser may not be able to fetch
        <code>@excalidraw/excalidraw</code> from the CDN.
      </div>
    </div>
    <script type="module">
      import React, { useEffect, useRef, useState } from "react";
      import { createRoot } from "react-dom/client";
      import { Excalidraw } from "@excalidraw/excalidraw";

      const pollMs = Number(new URLSearchParams(location.search).get("poll") || "1000");

      function normalizeScene(data) {
        return {
          elements: Array.isArray(data.elements) ? data.elements : [],
          appState: {
            viewBackgroundColor: "#ffffff",
            ...(data.appState || {}),
          },
          files: data.files || {},
        };
      }

      function App() {
        const [scene, setScene] = useState(null);
        const [status, setStatus] = useState("loading");
        const [error, setError] = useState("");
        const [fileName, setFileName] = useState("");
        const lastMtimeRef = useRef("");
        const apiRef = useRef(null);

        async function loadScene() {
          try {
            const response = await fetch(`/scene?t=${Date.now()}`, { cache: "no-store" });
            const payload = await response.json();
            if (!response.ok || payload.error) {
              throw new Error(payload.error || `HTTP ${response.status}`);
            }
            setFileName(payload.file || "");
            if (payload.mtime === lastMtimeRef.current) {
              return;
            }
            lastMtimeRef.current = payload.mtime;
            const nextScene = normalizeScene(payload.scene || {});
            setScene(nextScene);
            setStatus(`updated ${new Date().toLocaleTimeString()}`);
            setError("");
            if (apiRef.current) {
              apiRef.current.updateScene(nextScene);
            }
          } catch (err) {
            setError(err instanceof Error ? err.message : String(err));
            setStatus("error");
          }
        }

        useEffect(() => {
          loadScene();
          const id = window.setInterval(loadScene, pollMs);
          return () => window.clearInterval(id);
        }, []);

        return React.createElement(
          "div",
          { className: "shell" },
          React.createElement(
            "div",
            { className: "bar" },
            React.createElement("div", { className: "file", title: fileName }, fileName || "Excalidraw preview"),
            React.createElement("div", { className: `status ${error ? "error" : ""}` }, error || status)
          ),
          React.createElement(
            "div",
            { className: "canvas" },
            scene &&
              React.createElement(Excalidraw, {
                initialData: scene,
                excalidrawAPI: (api) => {
                  apiRef.current = api;
                },
              })
          )
        );
      }

      createRoot(document.getElementById("root")).render(React.createElement(App));
    </script>
  </body>
</html>
"""


class ReusableTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True


def read_scene(path: Path) -> dict:
    try:
        with path.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError("Expected a top-level JSON object")
    return data


def make_handler(scene_path: Path, poll_ms: int):
    class PreviewHandler(BaseHTTPRequestHandler):
        server_version = "ExcalidrawPreview/1.0"

        def log_message(self, format: str, *args: object) -> None:
            sys.stderr.write("%s - %s\n" % (self.log_date_time_string(), format % args))

        def send_bytes(self, body: bytes, content_type: str, status: HTTPStatus = HTTPStatus.OK) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(body)

        def send_json(self, payload: dict, status: HTTPStatus = HTTPStatus.OK) -> None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_bytes(body, "application/json; charset=utf-8", status)

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            if parsed.path in ("", "/"):
                query = parse_qs(parsed.query)
                current_poll = query.get("poll", [str(poll_ms)])[0]
                body = HTML.replace("pollMs = Number(new URLSearchParams(location.search).get(\"poll\") || \"1000\")",
                                    f"pollMs = Number(new URLSearchParams(location.search).get(\"poll\") || \"{current_poll}\")")
                self.send_bytes(body.encode("utf-8"), "text/html; charset=utf-8")
                return

            if parsed.path == "/scene":
                try:
                    scene = read_scene(scene_path)
                    stat = scene_path.stat()
                    self.send_json(
                        {
                            "file": str(scene_path),
                            "mtime": str(stat.st_mtime_ns),
                            "scene": scene,
                        }
                    )
                except OSError as exc:
                    self.send_json({"error": str(exc)}, HTTPStatus.NOT_FOUND)
                except ValueError as exc:
                    self.send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
                return

            if parsed.path == "/raw":
                try:
                    body = scene_path.read_bytes()
                except OSError as exc:
                    self.send_json({"error": str(exc)}, HTTPStatus.NOT_FOUND)
                    return
                content_type = mimetypes.guess_type(scene_path.name)[0] or "application/json"
                self.send_bytes(body, content_type)
                return

            self.send_json({"error": "Not found"}, HTTPStatus.NOT_FOUND)

        def do_HEAD(self) -> None:
            self.do_GET()

    return PreviewHandler


def command_serve(args: argparse.Namespace) -> int:
    scene_path = Path(args.scene).expanduser().resolve()
    if not scene_path.exists():
        raise SystemExit(f"Scene file does not exist: {scene_path}")
    try:
        read_scene(scene_path)
    except ValueError as exc:
        raise SystemExit(f"{scene_path}: {exc}") from exc

    handler = make_handler(scene_path, args.poll_ms)
    with ReusableTCPServer((args.host, args.port), handler) as server:
        host, port = server.server_address
        display_host = "127.0.0.1" if host in ("", "0.0.0.0") else host
        print(f"Previewing {scene_path}", flush=True)
        print(f"Open http://{display_host}:{port}/", flush=True)
        print("Press Ctrl+C to stop.", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nStopped.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Serve a live browser preview for a .excalidraw file.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent(
            """\
            Examples:
              scripts/preview_excalidraw.py examples/flowchart.excalidraw
              scripts/preview_excalidraw.py examples/flowchart.excalidraw --port 8123 --poll-ms 500
            """
        ),
    )
    parser.add_argument("scene", help="Path to a .excalidraw or .excalidraw.json file")
    parser.add_argument("--host", default="127.0.0.1", help="Host to bind, default: 127.0.0.1")
    parser.add_argument("--port", type=int, default=8123, help="Port to bind, default: 8123")
    parser.add_argument("--poll-ms", type=int, default=1000, help="Browser polling interval, default: 1000")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return command_serve(args)


if __name__ == "__main__":
    raise SystemExit(main())
