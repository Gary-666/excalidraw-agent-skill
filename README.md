# Excalidraw Skills

Codex skill for creating, editing, inspecting, and validating editable Excalidraw diagrams.

This skill helps agents produce `.excalidraw` JSON files for architecture diagrams, flowcharts, wireframes, dashboards, timelines, canvases, mind maps, and brainstorm boards.

## Contents

- `SKILL.md`: main skill instructions and routing guidance.
- `agents/openai.yaml`: agent-facing metadata and default prompt.
- `references/`: focused guidance for file format, element patterns, layouts, libraries, and quality checks.
- `snippets/`: reusable JSON fragments for common Excalidraw elements.
- `examples/`: complete sample `.excalidraw` scenes.
- `scripts/import_library_item.py`: helper for listing and importing items from `.excalidrawlib` files.

## Usage

Use the skill in Codex with a prompt such as:

```text
Use $excalidraw-skills to create an editable software architecture diagram as a .excalidraw file.
```

The skill will guide the agent to:

1. Choose the right diagram pattern.
2. Read only the relevant reference files.
3. Create valid `.excalidraw` JSON.
4. Use snippets or library items when helpful.
5. Validate the final scene with the quality checklist.

## Library Helper

List items in a local Excalidraw library:

```bash
scripts/import_library_item.py list path/to/library.excalidrawlib
```

Import a library item into an existing scene:

```bash
scripts/import_library_item.py import path/to/library.excalidrawlib scene.excalidraw output.excalidraw --item 0 --x 100 --y 100
```

The helper remaps element IDs, group IDs, bindings, and embedded files so imported items can be merged into a scene safely.

## Development Notes

- Keep generated examples as valid `.excalidraw` JSON.
- Prefer small, focused references over one large instruction file.
- Add reusable element patterns to `snippets/` when they are generally useful.
- Run the quality checklist in `references/quality-checklist.md` before shipping new examples or guidance.

