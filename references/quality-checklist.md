# Quality Checklist

Use this checklist before delivering an `.excalidraw` file.

## JSON Validity

- The file parses as JSON.
- Top-level `type`, `version`, `source`, `elements`, `appState`, and `files` exist.
- `elements` is an array.
- `files` is an object.

## Element Integrity

- Every element has a unique `id`.
- No visible element has zero width and zero height.
- Text elements include `text`, `originalText`, `fontSize`, `fontFamily`, and `lineHeight`.
- Arrows and lines include `points`.
- Deleted elements are not used unless intentionally preserving history.

## Visual Quality

- There is a clear title or central subject.
- Main reading direction is obvious.
- Related elements are grouped visually.
- Text is large enough to read.
- Labels do not obviously collide with shapes or arrows.
- Arrows point near their intended targets.
- Important elements are not piled at `(0, 0)`.
- Spacing is consistent.

## Scope Control

- The diagram answers the user's request without adding unrelated systems.
- Complex systems are grouped into layers or boundaries.
- Vendor logos or library-like symbols are used only when useful.
- The file remains editable: avoid replacing everything with one image.

## Library Imports

- Imported library elements have fresh unique IDs.
- Imported library group IDs and common bindings do not collide with existing scene elements.
- Imported symbols are positioned intentionally and not left at their original library coordinates.
- Library assets remain editable unless the user explicitly requested image-only output.

## Final Response

- Provide the absolute path to the created file.
- Mention simplified symbols or assumptions.
- Mention if validation could not be run.
