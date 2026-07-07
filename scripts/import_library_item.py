#!/usr/bin/env python3
"""Import Excalidraw library items into a scene file.

Usage:
  import_library_item.py list path/to/library.excalidrawlib
  import_library_item.py import path/to/library.excalidrawlib scene.excalidraw out.excalidraw --item 0 --x 100 --y 100
"""

from __future__ import annotations

import argparse
import copy
import json
import random
import sys
import uuid
from pathlib import Path
from typing import Any


def read_json(path: Path) -> dict[str, Any]:
    try:
        with path.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
    except json.JSONDecodeError as exc:
        raise SystemExit(f"Invalid JSON in {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise SystemExit(f"Expected a JSON object in {path}")
    return data


def write_json(path: Path, data: dict[str, Any]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2)
        handle.write("\n")


def library_items(library: dict[str, Any]) -> list[dict[str, Any]]:
    items = library.get("libraryItems")
    if not isinstance(items, list):
        raise SystemExit("Library file does not contain a libraryItems array")

    normalized = []
    for index, item in enumerate(items):
        if isinstance(item, list):
            item = {"id": str(index), "elements": item}
        if isinstance(item, dict) and isinstance(item.get("elements"), list):
            normalized.append(item)
    return normalized


def item_label(item: dict[str, Any], index: int) -> str:
    if item.get("name"):
        return str(item["name"])

    texts = []
    for element in item.get("elements", []):
        if isinstance(element, dict) and element.get("type") == "text" and element.get("text"):
            texts.append(str(element["text"]).strip())
    if texts:
        return " / ".join(texts[:2])[:80]

    return f"Library item {index}"


def find_item(items: list[dict[str, Any]], selector: str) -> dict[str, Any]:
    if selector.isdigit():
        index = int(selector)
        if 0 <= index < len(items):
            return items[index]
        raise SystemExit(f"Library item index out of range: {selector}")

    selector_lower = selector.lower()
    for index, item in enumerate(items):
        candidates = [str(item.get("id", "")), item_label(item, index)]
        if any(candidate.lower() == selector_lower for candidate in candidates):
            return item

    partial_matches = [
        item for index, item in enumerate(items) if selector_lower in item_label(item, index).lower()
    ]
    if len(partial_matches) == 1:
        return partial_matches[0]
    if len(partial_matches) > 1:
        raise SystemExit(f"Selector matched multiple library items: {selector}")
    raise SystemExit(f"Could not find library item: {selector}")


def element_bounds(elements: list[dict[str, Any]]) -> tuple[float, float]:
    visible = [element for element in elements if not element.get("isDeleted")]
    if not visible:
        return 0, 0
    min_x = min(float(element.get("x", 0)) for element in visible)
    min_y = min(float(element.get("y", 0)) for element in visible)
    return min_x, min_y


def random_nonce() -> int:
    return random.randint(1, 2_000_000_000)


def remap_binding(binding: Any, id_map: dict[str, str]) -> Any:
    if not isinstance(binding, dict):
        return binding
    remapped = copy.deepcopy(binding)
    element_id = remapped.get("elementId")
    if isinstance(element_id, str) and element_id in id_map:
        remapped["elementId"] = id_map[element_id]
    return remapped


def remap_bound_elements(bound_elements: Any, id_map: dict[str, str]) -> Any:
    if not isinstance(bound_elements, list):
        return bound_elements

    remapped = []
    for entry in bound_elements:
        if not isinstance(entry, dict):
            remapped.append(entry)
            continue
        copied = copy.deepcopy(entry)
        element_id = copied.get("id")
        if isinstance(element_id, str) and element_id in id_map:
            copied["id"] = id_map[element_id]
        remapped.append(copied)
    return remapped


def transform_elements(
    elements: list[dict[str, Any]],
    x: float,
    y: float,
    scale: float,
) -> list[dict[str, Any]]:
    min_x, min_y = element_bounds(elements)
    id_map = {
        str(element.get("id")): f"lib-{uuid.uuid4().hex[:12]}"
        for element in elements
        if isinstance(element.get("id"), str)
    }
    group_id_map: dict[str, str] = {}

    transformed = []
    for element in elements:
        copied = copy.deepcopy(element)

        old_id = copied.get("id")
        if isinstance(old_id, str):
            copied["id"] = id_map[old_id]
        else:
            copied["id"] = f"lib-{uuid.uuid4().hex[:12]}"

        copied["x"] = (float(copied.get("x", 0)) - min_x) * scale + x
        copied["y"] = (float(copied.get("y", 0)) - min_y) * scale + y
        copied["width"] = float(copied.get("width", 0)) * scale
        copied["height"] = float(copied.get("height", 0)) * scale
        copied["version"] = int(copied.get("version", 1)) + 1
        copied["versionNonce"] = random_nonce()
        copied["seed"] = int(copied.get("seed") or random_nonce())

        if isinstance(copied.get("fontSize"), (int, float)):
            copied["fontSize"] = float(copied["fontSize"]) * scale
        if isinstance(copied.get("baseline"), (int, float)):
            copied["baseline"] = float(copied["baseline"]) * scale

        if isinstance(copied.get("points"), list):
            copied["points"] = [
                [float(point[0]) * scale, float(point[1]) * scale]
                if isinstance(point, list) and len(point) >= 2
                else point
                for point in copied["points"]
            ]

        group_ids = copied.get("groupIds")
        if isinstance(group_ids, list):
            new_group_ids = []
            for group_id in group_ids:
                if not isinstance(group_id, str):
                    continue
                group_id_map.setdefault(group_id, f"lib-group-{uuid.uuid4().hex[:12]}")
                new_group_ids.append(group_id_map[group_id])
            copied["groupIds"] = new_group_ids

        container_id = copied.get("containerId")
        if isinstance(container_id, str) and container_id in id_map:
            copied["containerId"] = id_map[container_id]

        copied["boundElements"] = remap_bound_elements(copied.get("boundElements"), id_map)
        copied["startBinding"] = remap_binding(copied.get("startBinding"), id_map)
        copied["endBinding"] = remap_binding(copied.get("endBinding"), id_map)

        transformed.append(copied)

    return transformed


def merge_files(scene: dict[str, Any], library: dict[str, Any], item: dict[str, Any]) -> None:
    scene_files = scene.setdefault("files", {})
    if not isinstance(scene_files, dict):
        scene["files"] = scene_files = {}

    for source in (library.get("files"), item.get("files")):
        if isinstance(source, dict):
            scene_files.update(source)


def ensure_scene(scene: dict[str, Any]) -> None:
    if scene.get("type") != "excalidraw":
        raise SystemExit("Scene file must have type: excalidraw")
    if not isinstance(scene.get("elements"), list):
        raise SystemExit("Scene file must contain an elements array")
    if "appState" not in scene or not isinstance(scene["appState"], dict):
        scene["appState"] = {"gridSize": None, "viewBackgroundColor": "#ffffff"}
    if "files" not in scene or not isinstance(scene["files"], dict):
        scene["files"] = {}


def command_list(args: argparse.Namespace) -> None:
    library = read_json(Path(args.library))
    items = library_items(library)
    for index, item in enumerate(items):
        status = item.get("status", "unknown")
        item_id = item.get("id", "")
        print(f"{index}: {item_label(item, index)} | id={item_id} | status={status}")


def command_import(args: argparse.Namespace) -> None:
    if args.scale <= 0:
        raise SystemExit("--scale must be greater than 0")

    library_path = Path(args.library)
    scene_path = Path(args.scene)
    output_path = Path(args.output)

    library = read_json(library_path)
    scene = read_json(scene_path)
    ensure_scene(scene)

    items = library_items(library)
    item = find_item(items, args.item)
    imported = transform_elements(item["elements"], args.x, args.y, args.scale)

    scene["elements"].extend(imported)
    merge_files(scene, library, item)
    write_json(output_path, scene)
    print(f"Imported {len(imported)} elements into {output_path}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Import Excalidraw library items into scenes.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    list_parser = subparsers.add_parser("list", help="List library items")
    list_parser.add_argument("library")
    list_parser.set_defaults(func=command_list)

    import_parser = subparsers.add_parser("import", help="Import one library item into a scene")
    import_parser.add_argument("library")
    import_parser.add_argument("scene")
    import_parser.add_argument("output")
    import_parser.add_argument("--item", required=True, help="Item index, id, exact label, or unique label substring")
    import_parser.add_argument("--x", type=float, default=0)
    import_parser.add_argument("--y", type=float, default=0)
    import_parser.add_argument("--scale", type=float, default=1)
    import_parser.set_defaults(func=command_import)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
