# Element Patterns

Use this reference when composing common Excalidraw objects.

## Labeled Card

Use for services, screens, modules, people, and conceptual blocks.

- Rectangle background.
- Text title centered or left aligned.
- Optional subtitle text below.
- Group all card elements with one `groupId`.
- Keep text inset at least 12 px from card edges.

Recommended size: `180 x 90` for architecture nodes, `240 x 120` for wireframe cards.

See `snippets/card.json`.

## Sticky Note

Use for brainstorms, retrospectives, planning, and canvases.

- Rectangle with pastel background.
- Short text, left aligned.
- Keep notes consistent size in a grid.

See `snippets/sticky-note.json`.

## Arrow With Label

Use for flow direction and relationships.

- Use `type: "arrow"`.
- Keep arrows horizontal or vertical when possible.
- Put label text near the midpoint as a separate text element.
- Use `endArrowhead: "arrow"`.
- Use dashed style for optional, async, or indirect relationships.

See `snippets/arrow.json`.

## Boundary / Container

Use for cloud, trust boundary, subsystem, swimlane, or deployment zone.

- Use a large rectangle with transparent or very light background.
- Use dashed stroke for logical boundaries.
- Put a title text near the top-left.
- Place contained elements with at least 24 px padding.

## Database Symbol

When no library item is available, approximate a database with:

- Main rectangle.
- Ellipse at the top.
- Optional short horizontal curve/line near the bottom.
- Label centered.

Prefer official library icons only when the user needs recognizable vendor or technology branding.

## Decision Node

Use diamonds for yes/no or branching logic.

- Keep decision text short.
- Place branch labels on arrows, not inside the diamond.
- Use two or three outgoing arrows maximum when possible.

## Swimlane

Use for process diagrams with owners or phases.

- One large outer rectangle.
- Horizontal or vertical lane dividers.
- Lane labels at the start of each lane.
- Flow arrows should remain inside or between lanes with clear crossing points.

See `snippets/swimlane.json`.
