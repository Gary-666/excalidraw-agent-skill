---
name: excalidraw-skills
description: Create, edit, inspect, improve, render, preview, and validate Excalidraw drawings and `.excalidraw` JSON files. Use when a user asks Codex to produce an Excalidraw file, convert a diagram idea into Excalidraw, improve an existing Excalidraw scene, use Excalidraw libraries, render or live-preview an Excalidraw file, or create agent-friendly visual diagrams such as software architecture diagrams, flowcharts, wireframes, dashboards, timelines, canvases, and brainstorm boards.
---

# Excalidraw Skills

Use this skill to produce `.excalidraw` files that open cleanly in Excalidraw and read well as hand-drawn diagrams.

## Core Workflow

1. Identify the drawing type: architecture, flowchart, wireframe, dashboard, timeline, canvas, mindmap, or brainstorm board.
2. Read only the relevant reference files:
   - File structure: `references/excalidraw-file-format.md`
   - Common shapes and JSON patterns: `references/element-patterns.md`
   - Diagram layouts: `references/layout-patterns.md`
   - Official/community libraries: `references/library-guide.md`
   - Rendering and live preview: `references/rendering-guide.md`
   - Final review: `references/quality-checklist.md`
3. Start from a small valid scene. Use `snippets/scene-base.json` if helpful.
4. Create elements with stable IDs, meaningful positions, readable text, and consistent styling.
5. Prefer simple native Excalidraw primitives. Use local `.excalidrawlib` files only when icons, cloud services, UI kits, or specialized symbols materially improve the diagram.
6. Save the result as a `.excalidraw` JSON file unless the user asks for another format.
7. For visual layout changes, render or preview the scene before responding.
8. Run the quality checklist before responding.

## Diagram Defaults

- Architecture: use a layered or hub-and-spoke layout, with users/clients on the left or top, services in the middle, data stores at the bottom or right, and external systems outside a boundary.
- Flowchart: use top-to-bottom or left-to-right flow, diamonds for decisions, rounded rectangles for start/end, and labeled arrows for branches.
- Wireframe: use device/browser frames, grayscale surfaces, and grouped UI regions. Avoid polished marketing decoration.
- Dashboard: use a grid of panels, compact titles, chart placeholders, and clear metric hierarchy.
- Brainstorm/canvas: use sticky notes, lanes, or sections with generous spacing.

## Authoring Rules

- Always emit valid JSON for `.excalidraw` files.
- Include top-level `type`, `version`, `source`, `elements`, `appState`, and `files`.
- Give every element a unique `id`, positive dimensions where applicable, and a reasonable `seed`.
- Keep coordinates away from all elements piling at `(0, 0)`.
- Add text as separate text elements when labels need predictable placement.
- Group compound objects with shared `groupIds`.
- Bind arrows only when confident; otherwise place arrow endpoints visually near the target elements.
- Keep `appState` minimal. Do not dump unrelated editor state.

## Library Workflow

Use this workflow when the user asks for library assets, vendor icons, UI kits, device frames, or reusable symbols:

1. Read `references/library-guide.md`.
2. Look for local `.excalidrawlib` files in `libraries/`, the user's workspace, or a user-provided path.
3. List available items with `scripts/import_library_item.py list <library.excalidrawlib>`.
4. Import a matching item with `scripts/import_library_item.py import <library.excalidrawlib> <scene.excalidraw> <output.excalidraw> --item <index-or-id-or-label> --x <x> --y <y>`.
5. Continue editing the output scene as needed, keeping labels, spacing, and grouping consistent.
6. If no suitable library file is available, use simplified native primitives and mention that fallback in the final response.

## Rendering Workflow

Use this workflow when the user asks to render, preview, visually inspect, or iterate on a `.excalidraw` file:

1. Read `references/rendering-guide.md`.
2. Run `scripts/preview_excalidraw.py <scene.excalidraw>` to start a local live preview.
3. Open the reported `http://127.0.0.1:<port>/` URL in the available browser surface.
4. Keep editing the `.excalidraw` file; the preview page reloads scene data automatically.
5. If the preview cannot load the Excalidraw web package, fall back to JSON validation and mention the preview limitation.

## Useful Resources

- `examples/software-architecture.excalidraw`: small layered architecture scene.
- `examples/flowchart.excalidraw`: simple decision flow.
- `examples/wireframe.excalidraw`: low-fidelity web app wireframe.
- `scripts/import_library_item.py`: list and import items from local `.excalidrawlib` files into a scene.
- `scripts/preview_excalidraw.py`: serve a live browser preview for a local `.excalidraw` file.
- `snippets/card.json`, `snippets/arrow.json`, `snippets/sticky-note.json`, and `snippets/swimlane.json`: copyable element patterns.

## Output Practice

When creating a file, place it in the user's workspace with a descriptive name such as `system-architecture.excalidraw`. In the final answer, state the created path and mention any notable assumptions or limitations.
