# Rendering and Live Preview

Use this guide when a task requires visual inspection, live preview, or iterative rendering of a `.excalidraw` file.

## Preferred Agent Workflow

Start the bundled preview server:

```bash
scripts/preview_excalidraw.py path/to/scene.excalidraw
```

Open the reported local URL, usually:

```text
http://127.0.0.1:8123/
```

The preview page polls the scene file and calls the Excalidraw web renderer whenever the file changes. Keep the server running while editing the scene.

Use a different port when needed:

```bash
scripts/preview_excalidraw.py path/to/scene.excalidraw --port 8124 --poll-ms 500
```

## Requirements and Limits

- The preview server itself is a self-contained Python script.
- The browser page imports React and `@excalidraw/excalidraw` from a CDN, so first load requires network access from the browser.
- If the CDN cannot load, the page shows a loading/fallback message. In that case, validate the JSON and inspect structure manually, or use a local VS Code Excalidraw extension if available.
- The preview updates from disk; it is intended for agent verification, not collaborative editing.

## VS Code Option

For human editing in VS Code, the `pomdtr.excalidraw-editor` extension can open `.excalidraw`, `.excalidraw.json`, `.excalidraw.svg`, and `.excalidraw.png` files directly.

Install command:

```bash
code --install-extension pomdtr.excalidraw-editor
```

Use VS Code preview when the user wants manual editing. Use `scripts/preview_excalidraw.py` when Codex needs a browser-accessible local preview for validation.

