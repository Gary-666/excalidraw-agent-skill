# Excalidraw File Format

Use this reference when generating, editing, or validating `.excalidraw` JSON.

## Minimal Scene

```json
{
  "type": "excalidraw",
  "version": 2,
  "source": "https://excalidraw.com",
  "elements": [],
  "appState": {
    "gridSize": null,
    "viewBackgroundColor": "#ffffff"
  },
  "files": {}
}
```

## Top-Level Fields

- `type`: use `"excalidraw"` for scene files.
- `version`: use `2`.
- `source`: use `"https://excalidraw.com"` unless the environment needs a custom source.
- `elements`: array of Excalidraw elements. This is the main drawing.
- `appState`: keep minimal. Usually `gridSize`, `viewBackgroundColor`, and optionally current view settings are enough.
- `files`: object for embedded binary assets. Use `{}` when no images are embedded.

## Common Element Fields

Most elements need:

- `id`: unique string.
- `type`: usually `rectangle`, `ellipse`, `diamond`, `arrow`, `line`, or `text`.
- `x`, `y`, `width`, `height`, `angle`.
- `strokeColor`, `backgroundColor`, `fillStyle`, `strokeWidth`, `strokeStyle`, `roughness`, `opacity`.
- `seed`, `version`, `versionNonce`, `isDeleted`.
- `groupIds`: array.
- `boundElements`: `null` or binding metadata.
- `link`: `null`.
- `locked`: boolean.

Text elements also need:

- `text`
- `fontSize`
- `fontFamily`
- `textAlign`
- `verticalAlign`
- `containerId`
- `originalText`
- `lineHeight`

Linear elements such as arrows also need:

- `points`: relative points from the element origin.
- `startBinding`, `endBinding`: use `null` unless reliable binding data is available.
- `startArrowhead`, `endArrowhead`.

## Practical Defaults

Use these defaults unless a diagram needs a different style:

```json
{
  "fillStyle": "solid",
  "strokeWidth": 2,
  "strokeStyle": "solid",
  "roughness": 1,
  "opacity": 100,
  "angle": 0,
  "backgroundColor": "#ffffff",
  "strokeColor": "#1e1e1e",
  "groupIds": [],
  "boundElements": null,
  "link": null,
  "locked": false
}
```

## Common Pitfalls

- Do not omit `files`; Excalidraw expects it even when empty.
- Do not put library items directly into a scene unless converting their elements into scene elements.
- Do not reuse IDs across elements.
- Do not reuse group IDs from imported library items when those IDs could collide with existing scene groups.
- Do not create text with zero width or height.
- Do not place all elements at the same coordinate.
- Do not rely on `appState` for diagram content.
