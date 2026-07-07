# Excalidraw Library Guide

Use this reference when a diagram benefits from recognizable icons, UI components, device frames, or specialized symbols.

## Rule Of Thumb

Use native shapes first. Reach for library items when they reduce ambiguity or save substantial drawing effort.

Good library use:

- Cloud provider icons.
- Technology logos.
- Mobile and browser frames.
- UI component kits.
- Charts and planning templates.
- Architecture symbols that would be tedious to draw manually.

Avoid library use:

- A single arrow, square, label, or simple card.
- Logos when generic symbols are clearer.
- Vendor icons when the user did not ask for a vendor-specific diagram.

## Recommended Public Libraries

These are useful categories from the public Excalidraw library ecosystem.

Architecture and software:

- Software Architecture
- Cloud
- Cloud Design Patterns
- IT Logos
- Software Logos
- Technology Logos

Cloud:

- AWS Serverless Icons
- AWS Simple Icons
- Azure cloud services icons
- Cloud

Product and UI:

- Web Kit
- Mobile Kit
- Lo-Fi Wireframing Kit
- Forms
- Dropdowns
- Apple Devices Frames
- Desktop Resolutions

Data and planning:

- Charts
- Data Viz
- Graphs
- Gantt Diagram
- Sticky Notes
- Business Model Templates
- Customer Journey Map

Story and presentation:

- Stick Figures
- Storytelling
- Presentation Templates
- Bubbles

## If Library Files Are Not Available

Fallback to simplified primitives:

- Use labeled cards instead of logos.
- Use a cylinder approximation for databases.
- Use dashed rectangles for clouds/accounts/regions.
- Use browser or phone outlines for device frames.
- Mention in the final response that the diagram uses simplified symbols.

## Local Library Files

Use local libraries before approximating symbols. Look for `.excalidrawlib` files in:

- `libraries/` inside this skill.
- The current user workspace.
- A path explicitly provided by the user.

Do not download libraries unless the user explicitly asks and network access is available.

## Handling `.excalidrawlib`

Do not confuse scene files and library files:

- `.excalidraw` contains a drawing scene.
- `.excalidrawlib` contains reusable library items.

When using a library item in a scene, copy or convert its elements into the scene and assign fresh IDs if needed.

Use `scripts/import_library_item.py` for this whenever possible:

```bash
python3 scripts/import_library_item.py list libraries/example.excalidrawlib
python3 scripts/import_library_item.py import libraries/example.excalidrawlib scene.excalidraw scene-with-icon.excalidraw --item 0 --x 120 --y 160
```

The script rewrites element IDs, group IDs, common bindings, coordinates, and scale. After importing, inspect the result for label collisions and adjust surrounding elements.
