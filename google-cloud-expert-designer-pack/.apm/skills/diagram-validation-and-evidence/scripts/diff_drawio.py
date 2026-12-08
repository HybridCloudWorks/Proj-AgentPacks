#!/usr/bin/env python3
"""Compare an original .drawio file with an updated one against an approved change manifest. Read-only.

Every difference is classified:
  AUTHORIZED  the manifest names the cell and the property, the addition, the deletion or the page change
  DEPENDENT   a consequence of an authorized change, of a class the manifest permits (see below)
  UNEXPECTED  anything else; one UNEXPECTED change fails the comparison

Compared per page, by cell ID: label, style (as keys and values, so key order is not a change), geometry, parent,
source, target, waypoints, order (drawing order), visibility, locked, and metadata (the attributes of an object or
UserObject wrapper and any other attribute of the cell). Also compared: pages added, removed, renamed or reordered,
whether a page is compressed, and the attributes of each page's mxGraphModel (page size, grid, background), which no
manifest can authorize.

Dependent classes, each accepted only when listed in permitted_dependent_changes and only on a cell listed in
target_cell_ids:
  container_resize       the container of an authorized addition, or one of its ancestors, grows; it does not move
  edge_reroute_incident  waypoints change on an edge attached to an authorized added, deleted or moved cell, or to a
                         container resized as above; its endpoints, label and style do not change
  label_cell_follow      a label cell moves with its authorized edge, or is removed with an authorized deleted edge
  child_follow_parent    a re-parented cell's coordinates change so that its absolute position stays the same

Text: a cell whose meaning did not change must keep its text and the whitespace in front of it. The text around the
cells of a page and the text outside the pages must stay exactly as written; a page-level change excuses the opening
tags of that page's diagram and mxGraphModel only. Anything else is listed as REWRITTEN and fails: the file was
written again instead of edited. --meaning-only lists such cells and does not fail on them.

Baseline: check_drawio.py (next to this script) runs on both files without --strict. A finding the original already
had is reported and does not fail. A finding the update introduces, or one that rises from warning to error, fails.

Usage: python diff_drawio.py ORIGINAL UPDATED --manifest MANIFEST.json [--meaning-only] [--json]
       python diff_drawio.py ORIGINAL UPDATED [--json]            list the differences, unclassified (exit 2)
       python diff_drawio.py --preflight ORIGINAL --manifest MANIFEST.json [--json]   may the edit begin?
       python diff_drawio.py --inventory FILE [--json]            pages, cells, digest and baseline, to draft a manifest
       python diff_drawio.py --digest MANIFEST.json               print the manifest_sha256 to record on approval
Exit status: 0 PASS; 1 FAIL; 2 SEMANTIC_DIFF_NOT_RUN: a file or the manifest could not be read, the manifest is
invalid, not approved or not for this original, or the original has a defect that makes comparison unreliable.
This script never writes a file. It cannot prove that the approval happened, only that the result stays inside it.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import xml.etree.ElementTree as ET  # nosec B405 - parsing goes through check_drawio.parse_xml, which refuses DTDs
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path
from xml.parsers import expat

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True  # this script never writes a file, a bytecode cache beside itself included
import check_drawio  # noqa: E402  (the checker that ships beside this script)

SCHEMA_VERSIONS = ("1.0",)
OPERATIONS = ("UPDATE", "REPAIR", "REFLOW")
PROPERTIES = ("label", "style", "geometry", "parent", "source", "target", "waypoints", "order", "visibility", "locked",
              "metadata")
REFLOW_PROPERTIES = frozenset({"geometry", "waypoints", "order"})
DEPENDENT_CLASSES = ("container_resize", "edge_reroute_incident", "label_cell_follow", "child_follow_parent")
REPAIR_CLASSES = ("compressed_page", "duplicate_id", "missing_root_cells", "dangling_parent", "unparseable_xml")
ADDITION_KINDS = ("vertex", "edge", "container", "label", "layer")
PAGE_ACTIONS = ("add", "remove", "rename", "reorder")
APPROVAL_FIELDS = ("approval_status", "approval_reference", "approved_by", "approved_at", "manifest_sha256")
REQUIRED = {"schema_version": str, "operation": str, "source_diagram": dict, "target_diagram": dict,
            "target_pages": list, "target_cell_ids": list, "authorized_additions": list,
            "authorized_modifications": list, "authorized_deletions": list, "permitted_dependent_changes": list,
            "approval_status": str, "approval_reference": str}
MAX_MANIFEST_BYTES = 2 * 1024 * 1024
TOLERANCE = 0.01
KNOWN_FIELDS = frozenset(REQUIRED) | frozenset(APPROVAL_FIELDS) | {"authorized_page_changes", "authorized_structural_repairs"}
REPAIR_PROPERTIES = frozenset(PROPERTIES) - {"label", "style"}
ROUTING_PROPERTIES = frozenset({"waypoints", "source", "target", "geometry"})
NUMBER = re.compile(r"-?[0-9]+(\.[0-9]+)?([eE][-+]?[0-9]+)?")
TIMESTAMP = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z")
NOT_RUN = "SEMANTIC_DIFF_NOT_RUN"


class NotRun(Exception):
    """The comparison could not be made. Carries the reasons."""

    def __init__(self, *reasons: str) -> None:
        super().__init__("; ".join(reasons))
        self.reasons = list(reasons)


def digest_of_file(path: Path) -> str:
    """SHA-256 of the file with CRLF read as LF, so a checkout's line endings do not change the digest."""
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def digest_of_manifest(manifest: dict) -> str:
    """SHA-256 of the manifest without its approval fields: keys sorted, no spaces, UTF-8."""
    body = {k: v for k, v in manifest.items() if k not in APPROVAL_FIELDS}
    text = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _number(value: str) -> object:
    """A plain decimal as a number, so 200 equals 200.0; any other spelling stays the text draw.io would read."""
    if isinstance(value, str) and NUMBER.fullmatch(value):
        return round(float(value), 4)
    return value


def _text(value: str | None) -> str:
    return (value or "").strip()


def _style(raw: str) -> dict[str, str]:
    """Style keys and values exactly as written: draw.io does not trim them, so neither does the comparison."""
    out: dict[str, str] = {}
    for part in raw.split(";"):
        if part == "":
            continue
        key, _, value = part.partition("=")
        out[key] = value if key not in out else out[key] + "\x00" + value
    return out


def _canonical(element: ET.Element) -> tuple:
    """An element as nested tuples: attributes sorted, numbers normalized, order of children kept."""
    return (element.tag, tuple(sorted((k, _number(v)) for k, v in element.attrib.items())),
            tuple(_canonical(child) for child in element), _text(element.text), _text(element.tail))


def _cell(element: ET.Element, position: int) -> dict | None:
    if element.tag == "mxCell":
        cell, wrapper = element, None
    elif element.tag in ("UserObject", "object") and element.find("mxCell") is not None:
        cell, wrapper = element.find("mxCell"), element
    else:
        return None
    attrs = dict(cell.attrib)
    style = _style(attrs.get("style", ""))
    locked = style.pop("locked", "0")
    metadata: dict[str, object] = {f"cell.{k}": v for k, v in attrs.items()
                                   if k not in ("id", "value", "style", "parent", "source", "target", "visible")}
    if wrapper is not None:
        metadata["wrapper"] = wrapper.tag
        metadata.update({f"wrapper.{k}": v for k, v in wrapper.attrib.items() if k not in ("id", "label")})
        metadata["wrapper.children"] = tuple(_canonical(c) for c in wrapper if c is not cell)
    geometry_element = cell.find("mxGeometry")
    edge = attrs.get("edge") == "1"
    geometry: object = None
    waypoints: object = ()
    box: dict[str, float] = {}
    if geometry_element is not None:
        routing = [c for c in geometry_element
                   if edge and (c.get("as") in ("points", "sourcePoint", "targetPoint"))]
        waypoints = tuple(_canonical(c) for c in routing)
        geometry = (tuple(sorted((k, _number(v)) for k, v in geometry_element.attrib.items())),
                    tuple(_canonical(c) for c in geometry_element if c not in routing))
        for key in ("x", "y", "width", "height"):
            value = _number(geometry_element.get(key, "0"))
            box[key] = value if isinstance(value, float) else 0.0
        box["relative"] = 1.0 if geometry_element.get("relative") == "1" else 0.0
    metadata["cell.children"] = tuple(_canonical(c) for c in cell if c is not geometry_element)
    outer = wrapper if wrapper is not None else cell
    stray = [_text(e.text) for e in outer.iter()] + [_text(e.tail) for e in outer.iter()]
    if any(stray):
        metadata["text"] = tuple(stray)
    return {"id": (wrapper if wrapper is not None else cell).get("id"),
            "label": wrapper.get("label", "") if wrapper is not None else attrs.get("value", ""),
            "style": style, "geometry": geometry, "parent": attrs.get("parent"), "source": attrs.get("source"),
            "target": attrs.get("target"), "waypoints": waypoints, "order": position,
            "visibility": attrs.get("visible", "1"), "locked": locked, "metadata": metadata,
            "vertex": attrs.get("vertex") == "1", "edge": edge, "box": box}


def read_document(path: Path) -> dict:
    """Pages and cells of a .drawio file, with nothing dropped that draw.io reads."""
    root = check_drawio.parse_xml(path.read_text(encoding="utf-8"))
    if root.tag == "mxGraphModel":
        diagrams: list[tuple[str | None, str, ET.Element | None, bool, str, dict]] = [
            (None, "(bare model)", root, False, "", {})]
    elif root.tag == "mxfile":
        diagrams = []
        for number, diagram in enumerate(root.findall("diagram"), 1):
            model, compressed, problem = check_drawio.decode_page(diagram)
            extra = {k: v for k, v in diagram.attrib.items() if k not in ("id", "name")}
            children = list(diagram)
            if children:  # an inline page: draw.io reads text before a child element, so neither may appear unseen
                beside = [_text(diagram.text)] + [_text(c.tail) for c in children]
                if any(beside):
                    extra["(text beside the model)"] = "\x00".join(beside)
                if len(children) > 1:
                    extra["(elements beside the model)"] = repr(tuple(_canonical(c) for c in children if c is not model))
            diagrams.append((diagram.get("id"), diagram.get("name") or f"Page-{number}", model, compressed, problem,
                             extra))
    else:
        raise ValueError(f"root element is <{root.tag}>, not <mxfile>")
    ids = Counter(d[0] for d in diagrams if d[0])
    pages: dict[str, dict] = {}
    for number, (page_id, name, model, compressed, problem, extra) in enumerate(diagrams, 1):
        key = page_id if page_id and ids[page_id] == 1 and not page_id.startswith("#") else f"#{number}"
        page = {"key": key, "name": name, "position": number, "compressed": compressed, "problem": problem,
                "attributes": dict(extra), "cells": {}, "duplicates": [], "other": [], "unsafe": []}
        if key.startswith("#"):  # the id does not identify this page, so it is compared as an attribute instead
            page["attributes"]["(diagram id)"] = page_id or ""
        pages[key] = page
        if compressed:
            page["unsafe"].append("compressed_page")
        if model is None or model.tag != "mxGraphModel" or model.find("root") is None:
            page["problem"] = problem or "page has no mxGraphModel with a root element"
            continue
        page["attributes"].update({f"model.{k}": v for k, v in model.attrib.items()})
        first_root = model.find("root")
        beside = [_text(model.text), _text(first_root.text)] + [_text(c.tail) for c in model]
        others = tuple(_canonical(c) for c in model if c is not first_root)
        if any(beside) or others:  # a second root or model text is content draw.io may read in place of the cells
            page["other"].append(("beside the root", tuple(beside), others))
        seen: Counter = Counter()
        for position, element in enumerate(list(model.find("root"))):
            cell = _cell(element, position)
            if cell is None or not cell["id"]:
                page["other"].append(_canonical(element))
                continue
            seen[cell["id"]] += 1
            occurrence = seen[cell["id"]]
            if occurrence > 1:
                page["duplicates"].append((cell["id"], occurrence))
            page["cells"][cell["id"] if occurrence == 1 else f"{cell['id']}#{occurrence}"] = cell
        cells = page["cells"]
        if page["duplicates"]:
            page["unsafe"].append("duplicate_id")
        if "0" not in cells or "1" not in cells:
            page["unsafe"].append("missing_root_cells")
        absent = set() if "missing_root_cells" not in page["unsafe"] else {"0", "1"} - cells.keys()
        if any(c["id"] != "0" and c["parent"] not in absent and (not c["parent"] or c["parent"] not in cells)
               for c in cells.values()):
            page["unsafe"].append("dangling_parent")
    return {"path": str(path), "sha256": digest_of_file(path), "pages": pages}


def _ref(item: object, *keys: str) -> tuple | None:
    if not isinstance(item, dict) or any(not isinstance(item.get(k), str) or not item.get(k) for k in keys):
        return None
    return tuple(item[k] for k in keys)


def read_manifest(path: Path) -> tuple[dict, list[str]]:
    """The manifest and every reason it cannot be used. An empty list means it is well formed."""
    data = path.read_bytes()
    if len(data) > MAX_MANIFEST_BYTES:
        raise NotRun(f"the manifest is larger than {MAX_MANIFEST_BYTES // 1048576} MB")
    try:
        manifest = json.loads(data.decode("utf-8-sig"))
    except (ValueError, RecursionError) as exc:  # not UTF-8, not JSON, or a number too long to read
        raise NotRun(f"the manifest is not valid JSON: {exc}") from exc
    if not isinstance(manifest, dict):
        raise NotRun("the manifest is not a JSON object")
    as_approved = digest_of_manifest(manifest)  # before the optional lists below are filled in
    problems = [f"'{field}' is missing or is not {kind.__name__}" for field, kind in REQUIRED.items()
                if not isinstance(manifest.get(field), kind)]
    unknown_fields = sorted(set(manifest) - KNOWN_FIELDS)
    if unknown_fields:
        problems.append(f"unknown field(s): {', '.join(unknown_fields)}; a misspelt field would be ignored")
    if problems:
        return manifest, problems
    if manifest["schema_version"] not in SCHEMA_VERSIONS:
        problems.append(f"schema_version '{manifest['schema_version']}' is not supported ({', '.join(SCHEMA_VERSIONS)})")
    operation = manifest["operation"]
    if operation == "REBUILD":
        problems.append("REBUILD does not use a manifest: it needs the user's explicit rebuild authorization, and "
                        "nothing is preserved to compare")
    elif operation not in OPERATIONS:
        problems.append(f"operation '{operation}' is not one of {', '.join(OPERATIONS)}")
    if manifest["approval_status"] not in ("PROPOSED", "APPROVED", "REJECTED"):
        problems.append("approval_status is not PROPOSED, APPROVED or REJECTED")
    source, target = manifest["source_diagram"], manifest["target_diagram"]
    if not isinstance(source.get("path"), str) or not isinstance(source.get("sha256"), str):
        problems.append("source_diagram needs a path and a sha256")
    if not isinstance(target.get("path"), str):
        problems.append("target_diagram needs a path")
    elif isinstance(source.get("path"), str) and _in_place(source["path"], target["path"], path):
        kept = source.get("original")
        if not isinstance(kept, dict) or not any(isinstance(kept.get(k), str) and kept[k].strip()
                                                 for k in ("kept_copy", "git_revision")):
            problems.append("source and target are the same file, so source_diagram.original must say where the "
                            "original is kept (kept_copy or git_revision)")
    manifest = dict(manifest)
    for field in ("authorized_page_changes", "authorized_structural_repairs"):
        if not isinstance(manifest.setdefault(field, []), list):
            problems.append(f"'{field}' is not a list")
            manifest[field] = []
    for item in manifest["target_pages"]:
        if _ref(item, "id") is None:
            problems.append(f"target_pages entry needs an id: {item!r}")
        elif "name" in item and not isinstance(item["name"], str):
            problems.append(f"target_pages entry '{item['id']}': name is not a string")
    listed_pages = [i["id"] for i in manifest["target_pages"] if _ref(i, "id") is not None]
    if len(listed_pages) != len(set(listed_pages)):
        problems.append("target_pages lists a page id more than once")
    for field in ("target_cell_ids", "authorized_deletions"):
        for item in manifest[field]:
            if _ref(item, "page", "cell") is None:
                problems.append(f"{field} entry needs page and cell: {item!r}")
    for item in manifest["authorized_additions"]:
        if _ref(item, "id", "page", "parent", "kind", "purpose") is None:
            problems.append(f"authorized_additions entry needs id, page, parent, kind and purpose: {item!r}")
        elif item["kind"] not in ADDITION_KINDS:
            problems.append(f"authorized_additions kind '{item['kind']}' is not one of {', '.join(ADDITION_KINDS)}")
    for item in manifest["authorized_modifications"]:
        properties = item.get("properties") if isinstance(item, dict) else None
        if _ref(item, "page", "cell") is None or not isinstance(properties, list) or not properties:
            problems.append(f"authorized_modifications entry needs page, cell and properties: {item!r}")
        else:
            unknown = [p for p in properties if p not in PROPERTIES]
            if unknown:
                problems.append(f"authorized_modifications for {item['cell']}: unknown properties {unknown}")
    for item in manifest["permitted_dependent_changes"]:
        if item not in DEPENDENT_CLASSES:
            problems.append(f"permitted_dependent_changes: '{item}' is not one of {', '.join(DEPENDENT_CLASSES)}")
    for item in manifest["authorized_page_changes"]:
        if _ref(item, "action", "id") is None or item["action"] not in PAGE_ACTIONS:
            problems.append(f"authorized_page_changes entry needs an id and an action ({', '.join(PAGE_ACTIONS)}): {item!r}")
        elif item["action"] in ("add", "rename") and _ref(item, "name") is None:
            problems.append(f"authorized_page_changes {item['action']} of '{item['id']}' needs the page's name")
    for item in manifest["authorized_structural_repairs"]:
        if not isinstance(item, dict) or item.get("class") not in REPAIR_CLASSES:
            problems.append(f"authorized_structural_repairs entry needs a class ({', '.join(REPAIR_CLASSES)}): {item!r}")
        elif "page" in item and not isinstance(item["page"], str):
            problems.append(f"authorized_structural_repairs {item['class']}: page is not a string")
        elif item["class"] != "unparseable_xml" and not isinstance(item.get("page"), str):
            problems.append(f"authorized_structural_repairs {item['class']} needs a page")
        elif item["class"] in ("duplicate_id", "dangling_parent") and not isinstance(item.get("cell"), str):
            problems.append(f"authorized_structural_repairs {item['class']} needs a cell")
        elif item["class"] == "duplicate_id" and (not isinstance(item.get("occurrence"), int) or item["occurrence"] < 2
                                                  or not isinstance(item.get("new_id"), str)):
            problems.append("authorized_structural_repairs duplicate_id needs occurrence (2 or more) and new_id")
    if problems:
        return manifest, problems
    if operation != "REPAIR" and manifest["authorized_structural_repairs"]:
        problems.append(f"{operation} cannot carry authorized_structural_repairs; a structural repair is a REPAIR")
    if operation == "REPAIR":
        if manifest["authorized_additions"] or manifest["authorized_deletions"] or manifest["authorized_page_changes"]:
            problems.append("REPAIR fixes structure only: it cannot add or delete cells or change pages; use UPDATE")
        for item in manifest["authorized_modifications"]:
            meaning = sorted(set(item["properties"]) - REPAIR_PROPERTIES)
            if meaning:
                problems.append(f"REPAIR cannot change {', '.join(meaning)} of {item['cell']}: that changes what the "
                                "diagram says; use UPDATE")
    if operation == "REFLOW":
        if manifest["authorized_additions"] or manifest["authorized_deletions"] or manifest["authorized_page_changes"]:
            problems.append("REFLOW changes layout only: it cannot add or delete cells or change pages; use UPDATE")
        for item in manifest["authorized_modifications"]:
            meaning = sorted(set(item["properties"]) - REFLOW_PROPERTIES)
            if meaning:
                problems.append(f"REFLOW cannot change {', '.join(meaning)} of {item['cell']}: those carry meaning; "
                                "use UPDATE")
    bound = {_ref(i, "page", "cell") for i in manifest["target_cell_ids"]}
    for field in ("authorized_modifications", "authorized_deletions"):
        for item in manifest[field]:
            if _ref(item, "page", "cell") not in bound:
                problems.append(f"{field}: {item['cell']} on page {item['page']} is not listed in target_cell_ids")
    if manifest["approval_status"] == "APPROVED":
        for field in ("approved_by", "approved_at", "manifest_sha256"):
            if not isinstance(manifest.get(field), str) or not manifest[field].strip():
                problems.append(f"an approved manifest records '{field}'")
        if isinstance(manifest.get("approved_at"), str) and not TIMESTAMP.fullmatch(manifest["approved_at"]):
            problems.append("approved_at is not a UTC time written as YYYY-MM-DDThh:mm:ssZ")
        if not manifest["approval_reference"].strip():
            problems.append("an approved manifest records where the approval is (approval_reference)")
        recorded = manifest.get("manifest_sha256")
        if isinstance(recorded, str) and recorded and recorded != as_approved:
            problems.append("manifest_sha256 does not match the manifest: it was changed after it was approved")
    return manifest, problems


def _existing_targets(manifest: dict, original: dict) -> list[str]:
    """Reasons the manifest does not fit this original."""
    problems = []
    pages = original["pages"]
    added_pages = {i["id"] for i in manifest["authorized_page_changes"] if i["action"] == "add"}
    for item in manifest["target_pages"]:
        if item["id"] not in pages:
            problems.append(f"target page '{item['id']}' is not in the original (pages: {', '.join(pages)})")
        elif "name" in item and item["name"] != pages[item["id"]]["name"]:
            problems.append(f"target page '{item['id']}' is named '{pages[item['id']]['name']}' in the original, not "
                            f"'{item['name']}': the manifest was written for another page or another version")
    listed = {i["id"] for i in manifest["target_pages"]}
    for field in ("target_cell_ids", "authorized_modifications", "authorized_deletions"):
        for item in manifest[field]:
            page = pages.get(item["page"])
            if item["page"] not in listed:
                problems.append(f"{field}: page '{item['page']}' is not listed in target_pages")
            elif page is not None and item["cell"] not in page["cells"]:
                problems.append(f"{field}: cell '{item['cell']}' is not on page '{item['page']}' of the original")
    for item in manifest["authorized_additions"]:
        page = pages.get(item["page"])
        if page is None and item["page"] not in added_pages:
            problems.append(f"authorized_additions: page '{item['page']}' is neither in the original nor being added")
        elif page is not None and item["page"] not in listed:
            problems.append(f"authorized_additions: page '{item['page']}' is not listed in target_pages")
        elif page is not None and item["id"] in page["cells"]:
            problems.append(f"authorized_additions: id '{item['id']}' already exists on page '{item['page']}'")
    return problems


def gate(manifest: dict, problems: list[str], original: dict, repairs: dict) -> list[str]:
    """Every reason the comparison, or the edit, cannot rest on this manifest and this original."""
    reasons = list(problems)
    if not reasons:
        reasons += _existing_targets(manifest, original)
        if manifest["source_diagram"]["sha256"] != original["sha256"]:
            reasons.append("the manifest was written for a different version of the original (source_diagram.sha256 "
                           f"is {manifest['source_diagram']['sha256'][:12]}..., this file is {original['sha256'][:12]}...)"
                           "; draft and approve it again")
    for key, page in original["pages"].items():
        for defect in page["unsafe"]:
            if defect == "compressed_page":
                continue  # a compressed page is decoded for comparison; preflight still asks for its repair
            if (key, defect) not in repairs:
                reasons.append(f"page '{key}' of the original has an unsafe defect ({defect}); repair it first, as a "
                               "REPAIR whose manifest lists it in authorized_structural_repairs")
        if page["problem"] and not page["cells"]:
            reasons.append(f"page '{key}' of the original could not be read: {page['problem']}")
    return reasons


def _ancestors(cells: dict, cell_id: str) -> list[str]:
    out, seen = [], {cell_id}
    cursor = cells.get(cell_id)
    while cursor and cursor["parent"] in cells and cursor["parent"] not in seen:
        out.append(cursor["parent"])
        seen.add(cursor["parent"])
        cursor = cells[cursor["parent"]]
    return out


def _absolute(cells: dict, cell_id: str) -> tuple[float, float]:
    x = y = 0.0
    for key in [cell_id] + _ancestors(cells, cell_id):
        box = cells[key]["box"]
        if cells[key]["vertex"] and box and not box.get("relative"):
            x, y = x + box.get("x", 0.0), y + box.get("y", 0.0)
    return x, y


def _moved(sequence_a: list[str], sequence_b: list[str], allowed: frozenset | set = frozenset()) -> set[str]:
    """Items common to both sequences whose order changed.

    The items in `allowed` are taken out first: when the rest keep their order, only allowed items moved, whichever
    of two swapped items a longest-common-run would have blamed."""
    def out_of_run(first: list[str], second: list[str]) -> set[str]:
        kept: set[str] = set()
        for block in SequenceMatcher(None, first, second, autojunk=False).get_matching_blocks():
            kept.update(first[block.a:block.a + block.size])
        return set(first) - kept

    if sequence_a == sequence_b:
        return set()
    moved = out_of_run([x for x in sequence_a if x not in allowed], [x for x in sequence_b if x not in allowed])
    place = {item: index for index, item in enumerate(sequence_b)}
    return moved | {item for index, item in enumerate(sequence_a) if item in allowed and place[item] != index}


def _changed_properties(before: dict, after: dict) -> list[str]:
    return [p for p in PROPERTIES if p != "order" and before[p] != after[p]]


def _signature(cell: dict) -> tuple:
    return (cell["label"], tuple(sorted(cell["style"].items())), cell["geometry"], cell["vertex"], cell["edge"])


def _geometry_attributes(cell: dict, *without: str) -> dict:
    return {k: v for k, v in (cell["geometry"][0] if cell["geometry"] else ()) if k not in without}


def _addition_problem(entry: dict | None, cell: dict, cells: dict) -> str:
    """Why an added cell is not the one the manifest authorizes, or an empty string."""
    if entry is None:
        return "not listed in authorized_additions"
    kind = entry["kind"]
    if cell["parent"] != entry["parent"]:
        return f"added under parent '{cell['parent']}', but the manifest authorizes parent '{entry['parent']}'"
    if kind == "edge" and (not cell["edge"] or cell["vertex"]):
        return "the manifest authorizes an edge, and this cell is not one"
    if kind == "layer" and (cell["parent"] != "0" or cell["vertex"] or cell["edge"]):
        return "the manifest authorizes a layer, and this cell is not a plain cell under the root"
    if kind in ("vertex", "container", "label") and (not cell["vertex"] or cell["edge"]):
        return f"the manifest authorizes a {kind}, and this cell is not a vertex"
    if kind == "label" and not cells.get(cell["parent"], {}).get("edge"):
        return "the manifest authorizes an edge label, and this cell's parent is not an edge"
    return ""


def _bare_root(cell_id: str, cell: dict) -> bool:
    """Cells 0 and 1 as draw.io writes them: no label, style, geometry, vertex or edge."""
    return (not cell["label"] and not cell["style"] and cell["geometry"] is None and not cell["vertex"]
            and not cell["edge"] and cell["parent"] == (None if cell_id == "0" else "0")
            and not any(cell["metadata"].values()))


def compare(original: dict, updated: dict, manifest: dict | None) -> dict:
    """Every difference between the two documents, classified when a manifest is given."""
    m = manifest or {"target_pages": [], "target_cell_ids": [], "authorized_additions": [],
                     "authorized_modifications": [], "authorized_deletions": [], "permitted_dependent_changes": [],
                     "authorized_page_changes": [], "authorized_structural_repairs": []}
    permitted = set(m["permitted_dependent_changes"])
    target_pages = {i["id"] for i in m["target_pages"]}
    bound = {(i["page"], i["cell"]) for i in m["target_cell_ids"]}
    additions = {(i["page"], i["id"]): i for i in m["authorized_additions"]}
    deletions = {(i["page"], i["cell"]) for i in m["authorized_deletions"]}
    modifications: dict[tuple, set] = {}
    for item in m["authorized_modifications"]:
        modifications.setdefault((item["page"], item["cell"]), set()).update(item["properties"])
    page_changes = {(i["action"], i["id"]): i for i in m["authorized_page_changes"]}
    repairs: dict[tuple, list[dict]] = {}
    for item in m["authorized_structural_repairs"]:
        repairs.setdefault((item.get("page"), item["class"]), []).append(item)
    changes: list[dict] = []
    not_applied: list[str] = []
    unused: list[str] = []

    def add(kind: str, page: str, cell: str | None, what: str, reason: str = "") -> None:
        changes.append({"classification": kind if manifest else "UNCLASSIFIED", "page": page, "cell": cell,
                        "change": what, "reason": reason if manifest else ""})

    before_pages, after_pages = original["pages"], updated["pages"]
    for key in after_pages.keys() - before_pages.keys():
        entry = page_changes.get(("add", key))
        ok = entry is not None and entry.get("name") == after_pages[key]["name"]
        add("AUTHORIZED" if ok else "UNEXPECTED", key, None, f"page added ('{after_pages[key]['name']}')",
            "authorized_page_changes" if ok else "no authorized_page_changes entry adds a page with this id and name")
        if after_pages[key]["other"] or after_pages[key]["duplicates"] or after_pages[key]["attributes"].keys() & {
                "(text beside the model)", "(elements beside the model)"}:
            add("UNEXPECTED", key, None, "the new page holds content other than uniquely identified cells",
                "only cells can be authorized")
        new_cells = after_pages[key]["cells"]
        for cell_id, cell in new_cells.items():
            if cell_id in ("0", "1") and ok and _bare_root(cell_id, cell):
                continue
            problem = _addition_problem(additions.get((key, cell_id)), cell, new_cells)
            add("UNEXPECTED" if problem or not ok else "AUTHORIZED", key, cell_id, "cell added on the new page",
                problem or ("authorized_additions" if ok else "the page itself is not authorized"))
    for key in before_pages.keys() - after_pages.keys():
        ok = ("remove", key) in page_changes
        add("AUTHORIZED" if ok else "UNEXPECTED", key, None,
            f"page removed ('{before_pages[key]['name']}', {len(before_pages[key]['cells'])} cells)",
            "authorized_page_changes" if ok else "no authorized_page_changes entry removes this page")
    common = [k for k in before_pages if k in after_pages]
    for key in _moved(common, [k for k in after_pages if k in before_pages],
                      {k for action, k in page_changes if action == "reorder"}):
        ok = ("reorder", key) in page_changes
        add("AUTHORIZED" if ok else "UNEXPECTED", key, None, "page moved in the page order",
            "authorized_page_changes" if ok else "no authorized_page_changes entry reorders this page")
    for action, key in page_changes:
        applied = {"add": key in after_pages and key not in before_pages,
                   "remove": key in before_pages and key not in after_pages,
                   "rename": key in common and before_pages[key]["name"] != after_pages[key]["name"],
                   "reorder": True}[action]
        if not applied:
            not_applied.append(f"page change '{action}' of page '{key}'")

    for key in common:
        before, after = before_pages[key], after_pages[key]
        in_scope = key in target_pages
        compressed_repair = (key, "compressed_page") in repairs

        def unexpected(reason: str) -> str:
            if compressed_repair:
                return "a compressed-page repair changes nothing but the page's encoding"
            return reason if in_scope else "the page is not listed in target_pages"

        if before["name"] != after["name"]:
            entry = page_changes.get(("rename", key))
            ok = entry is not None and entry.get("name", after["name"]) == after["name"]
            add("AUTHORIZED" if ok else "UNEXPECTED", key, None,
                f"page renamed from '{before['name']}' to '{after['name']}'",
                "authorized_page_changes" if ok else "no authorized_page_changes entry renames this page to that name")
        if before["compressed"] != after["compressed"]:
            ok = compressed_repair and before["compressed"] and not after["compressed"]
            add("AUTHORIZED" if ok else "UNEXPECTED", key, None,
                "page decoded from compressed to inline XML" if before["compressed"] else "page was compressed",
                "authorized_structural_repairs compressed_page" if ok
                else "no compressed_page repair authorizes re-encoding this page")
        elif compressed_repair:
            not_applied.append(f"compressed_page repair of page '{key}'")
        if before["attributes"] != after["attributes"]:
            names = sorted(k for k in before["attributes"].keys() | after["attributes"].keys()
                           if before["attributes"].get(k) != after["attributes"].get(k))
            add("UNEXPECTED", key, None, f"diagram-level attributes changed: {', '.join(names)}",
                "page size, grid, background and other diagram-level attributes cannot be authorized in schema 1.0")
        if before["other"] != after["other"]:
            add("UNEXPECTED", key, None, "content of the page's root other than cells changed",
                "only cells can be authorized")
        if after["duplicates"]:
            add("UNEXPECTED", key, None, "duplicate ids in the updated page: "
                + ", ".join(sorted({d[0] for d in after["duplicates"]})), "an edit never creates a duplicate id")

        old, new = dict(before["cells"]), dict(after["cells"])
        for repair in repairs.get((key, "duplicate_id"), []):
            occurrence_key = f"{repair['cell']}#{repair['occurrence']}"
            if occurrence_key in old and repair["new_id"] in new and repair["new_id"] not in old:
                old = {(repair["new_id"] if cid == occurrence_key else cid): cell for cid, cell in old.items()}
                add("AUTHORIZED", key, repair["new_id"],
                    f"id changed from duplicate '{repair['cell']}' (occurrence {repair['occurrence']})",
                    "authorized_structural_repairs duplicate_id")
            else:
                not_applied.append(f"duplicate_id repair of '{repair['cell']}' on page '{key}'")
        root_repair = (key, "missing_root_cells") in repairs
        reparent_ok = {r["cell"] for r in repairs.get((key, "dangling_parent"), [])}
        if root_repair:
            reparent_ok |= {cid for cid, c in old.items()
                            if cid != "0" and (not c["parent"] or c["parent"] not in old)}

        added = [cid for cid in new if cid not in old]
        removed = [cid for cid in old if cid not in new]
        shared = [cid for cid in old if cid in new]
        diffs = {cid: _changed_properties(old[cid], new[cid]) for cid in shared}
        for cid in _moved(shared, [cid for cid in new if cid in old],
                          {c for (p, c), allowed in modifications.items() if p == key and "order" in allowed}):
            diffs[cid].append("order")

        authorized_added: set[str] = set()
        for cid in added:
            entry = additions.get((key, cid))
            cell = new[cid]
            if root_repair and cid in ("0", "1"):
                bare = _bare_root(cid, cell)
                add("AUTHORIZED" if bare else "UNEXPECTED", key, cid, "root cell added",
                    "authorized_structural_repairs missing_root_cells" if bare
                    else "a repaired root cell carries no label, style, geometry, vertex or edge")
                continue
            reason = _addition_problem(entry, cell, new)
            if reason or not in_scope or compressed_repair:
                add("UNEXPECTED", key, cid, "cell added", unexpected(reason))
            else:
                authorized_added.add(cid)
                add("AUTHORIZED", key, cid, f"cell added ({entry['kind']})", "authorized_additions")
        for (page, cid), entry in additions.items():
            if page == key and cid not in new:
                not_applied.append(f"addition of '{cid}' on page '{key}'")

        authorized_removed = {cid for cid in removed
                              if (key, cid) in deletions and in_scope and not compressed_repair}
        for (page, cid) in deletions:
            if page == key and cid in new:
                not_applied.append(f"deletion of '{cid}' on page '{key}'")

        def allowed(cid: str, prop: str) -> bool:
            if not in_scope or compressed_repair:
                return False
            return prop in modifications.get((key, cid), ()) or (prop == "parent" and cid in reparent_ok)

        def dependent_ok(cid: str, name: str) -> bool:
            return in_scope and not compressed_repair and name in permitted and (key, cid) in bound

        touched = set(authorized_added) | authorized_removed
        touched |= {cid for cid in shared if any(p in diffs[cid] and allowed(cid, p) for p in ("geometry", "parent"))}
        holders: set[str] = set()
        for cid in authorized_added:
            holders.update(_ancestors(new, cid))
        resized: set[str] = set()
        for cid in shared:
            if "geometry" in diffs[cid] and not allowed(cid, "geometry") and cid in holders and old[cid]["vertex"]:
                a, b = old[cid]["box"], new[cid]["box"]
                if not a or not b or old[cid]["geometry"][1] != new[cid]["geometry"][1]:
                    continue
                same_place = (_geometry_attributes(old[cid], "width", "height")
                              == _geometry_attributes(new[cid], "width", "height"))
                grew = (b["width"] >= a["width"] - TOLERANCE and b["height"] >= a["height"] - TOLERANCE
                        and (b["width"] > a["width"] + TOLERANCE or b["height"] > a["height"] + TOLERANCE))
                if same_place and grew:
                    resized.add(cid)
        touched |= {cid for cid in resized if dependent_ok(cid, "container_resize")}

        for cid in shared:
            for prop in diffs[cid]:
                what = f"{prop} changed"
                if allowed(cid, prop):
                    add("AUTHORIZED", key, cid, what, "authorized_structural_repairs" if prop == "parent"
                        and cid in reparent_ok and prop not in modifications.get((key, cid), ()) else "authorized_modifications")
                elif prop == "geometry" and cid in resized and dependent_ok(cid, "container_resize"):
                    add("DEPENDENT", key, cid, what, "container_resize: it grew to hold an authorized addition")
                elif (prop == "geometry" and "parent" in diffs[cid] and allowed(cid, "parent")
                      and dependent_ok(cid, "child_follow_parent") and old[cid]["box"] and new[cid]["box"]
                      and old[cid]["geometry"][1] == new[cid]["geometry"][1]
                      and _geometry_attributes(old[cid], "x", "y") == _geometry_attributes(new[cid], "x", "y")
                      and abs(old[cid]["box"]["width"] - new[cid]["box"]["width"]) <= TOLERANCE
                      and abs(old[cid]["box"]["height"] - new[cid]["box"]["height"]) <= TOLERANCE
                      and all(abs(p - q) <= TOLERANCE for p, q in zip(_absolute(old, cid), _absolute(new, cid)))):
                    add("DEPENDENT", key, cid, what, "child_follow_parent: its absolute position is unchanged")
                elif (prop == "waypoints" and old[cid]["edge"] and dependent_ok(cid, "edge_reroute_incident")
                      and not {"source", "target", "label", "style"} & set(diffs[cid])
                      and {old[cid]["source"], old[cid]["target"], new[cid]["source"], new[cid]["target"]} & touched):
                    add("DEPENDENT", key, cid, what, "edge_reroute_incident: it is attached to a cell an authorized "
                        "change added, removed, moved or resized")
                elif (prop == "geometry" and "label" not in diffs[cid] and dependent_ok(cid, "label_cell_follow")
                      and old[cid]["parent"] == new[cid]["parent"] and old.get(old[cid]["parent"], {}).get("edge")
                      and _geometry_attributes(old[cid], "x", "y") == _geometry_attributes(new[cid], "x", "y")
                      and any(allowed(old[cid]["parent"], p) for p in diffs.get(old[cid]["parent"], [])
                              if p in ROUTING_PROPERTIES)):
                    add("DEPENDENT", key, cid, what, "label_cell_follow: it moved with its authorized edge")
                else:
                    add("UNEXPECTED", key, cid, what, unexpected(
                        "the manifest does not authorize this property of this cell" if (key, cid) in bound
                        else "the cell is not listed in target_cell_ids"))
        for (page, cid), properties in modifications.items():
            if page == key and cid in diffs and not set(properties) & set(diffs[cid]):
                unused.append(f"'{cid}' on page '{key}': authorized ({', '.join(sorted(properties))}) and unchanged")

        loose_added = {cid: _signature(new[cid]) for cid in added if cid not in authorized_added}
        for cid in removed:
            if cid in authorized_removed:
                add("AUTHORIZED", key, cid, "cell removed", "authorized_deletions")
            elif (old[cid]["parent"] in authorized_removed and old.get(old[cid]["parent"], {}).get("edge")
                  and dependent_ok(cid, "label_cell_follow")):
                add("DEPENDENT", key, cid, "cell removed", "label_cell_follow: its edge was an authorized deletion")
            else:
                twin = next((n for n, sig in loose_added.items() if sig == _signature(old[cid])), None)
                add("UNEXPECTED", key, cid, "cell removed" + (f" (the same content reappears as '{twin}': its id "
                    "changed)" if twin else ""), unexpected("not listed in authorized_deletions"))

    counts = Counter(c["classification"] for c in changes)
    return {"changes": changes, "counts": dict(counts), "not_applied": not_applied, "unused": unused}


def _tag_end(data: bytes, start: int) -> int:
    """The index after the '>' that closes the tag starting at `start`; a '>' inside a quoted value does not count."""
    quote = 0
    for index in range(start, len(data)):
        byte = data[index]
        if quote:
            if byte == quote:
                quote = 0
        elif byte in (34, 39):
            quote = byte
        elif byte == 62:
            return index + 1
    return len(data)


def _lead(data: bytes, begin: int) -> int:
    """Where the whitespace in front of `begin` starts: an element and the whitespace in front of it are one text."""
    while begin > 0 and data[begin - 1] in b" \t\r\n":
        begin -= 1
    return begin


def _without(data: bytes, begin: int, finish: int, spans: list[tuple[int, int]]) -> bytes:
    """data[begin:finish] with the spans inside it taken out."""
    parts, at = [], begin
    for start, stop in sorted(spans):
        if start >= at and stop <= finish:
            parts.append(data[at:start])
            at = stop
    parts.append(data[at:finish])
    return b"".join(parts)


def cell_text(data: bytes) -> tuple[dict[int, dict[tuple[str, int], bytes]], dict]:
    """The file's text in the three parts the comparison needs, each exactly as written.

    First, for each page by position: the text of every cell with the whitespace in front of it, by (cell id,
    occurrence). A page stored compressed has no cell text. Second, as {"file": ..., "pages": {position: (around,
    inner)}}: `file` is what stands outside the pages (declaration, comments, the mxfile element); `around` is what
    stands in a page around its cells (the diagram and mxGraphModel elements, root, comments, or the compressed
    text); `inner` is `around` without the opening tags of diagram and mxGraphModel, which is what a page-level
    change may alter."""
    parser = expat.ParserCreate()
    pages: dict[int, dict[tuple[str, int], bytes]] = {}
    stack: list[str] = []
    open_cell: list[tuple[int, int, str | None]] = []
    position = [0]
    cells_of: dict[int, list[tuple[int, int]]] = {}
    heads: dict[int, list[tuple[int, int]]] = {}
    page_open: dict[int, tuple[int, int]] = {}
    page_span: dict[int, tuple[int, int]] = {}

    def start(name: str, attrs: dict) -> None:
        begin = parser.CurrentByteIndex
        if (name == "diagram" and stack == ["mxfile"]) or (name in ("diagram", "mxGraphModel") and not stack):
            position[0] += 1
            page_open[position[0]] = (begin, _tag_end(data, begin))
            heads[position[0]] = [(begin, _tag_end(data, begin))]
        elif name == "mxGraphModel" and stack in (["mxfile", "diagram"], ["diagram"]):
            heads[position[0]].append((begin, _tag_end(data, begin)))
        if stack[-2:] == ["mxGraphModel", "root"]:
            open_cell.append((begin, _tag_end(data, begin), attrs.get("id")))
        stack.append(name)

    def end(name: str) -> None:
        stack.pop()
        if (name == "diagram" and stack == ["mxfile"]) or (name in ("diagram", "mxGraphModel") and not stack):
            begin, open_end = page_open[position[0]]
            finish = open_end if data[open_end - 2:open_end] == b"/>" else _tag_end(data, parser.CurrentByteIndex)
            page_span[position[0]] = (_lead(data, begin), finish)
        if stack[-2:] == ["mxGraphModel", "root"] and open_cell:
            begin, open_end, cell_id = open_cell.pop()
            finish = open_end if data[open_end - 2:open_end] == b"/>" else _tag_end(data, parser.CurrentByteIndex)
            begin = _lead(data, begin)
            cells = pages.setdefault(position[0], {})
            occurrence = sum(1 for found_id, _ in cells if found_id == cell_id)
            cells[(cell_id or "", occurrence)] = data[begin:finish]
            cells_of.setdefault(position[0], []).append((begin, finish))

    parser.StartElementHandler = start
    parser.EndElementHandler = end
    try:
        parser.Parse(data, True)
    except expat.ExpatError:
        return {}, {"file": b"", "pages": {}}
    around = {}
    for number, (begin, finish) in page_span.items():
        inside = cells_of.get(number, [])
        around[number] = (_without(data, begin, finish, inside), _without(data, begin, finish, inside + heads[number]))
    return pages, {"file": _without(data, 0, len(data), list(page_span.values())), "pages": around}


OUTSIDE_PAGES = "(text outside the pages: the declaration, a comment or the mxfile element)"
AROUND_CELLS = "(text around the cells: the page's wrapping elements, a comment or its compressed content)"


def rewritten_cells(original_path: Path, updated_path: Path, original: dict, updated: dict, touched: set) -> list[dict]:
    """Text that changed where no meaning did: what a tool that writes the whole file again leaves behind (attribute
    order, quoting, indentation, line endings), and what a targeted edit never does. Cells are compared one by one;
    so is the text around the cells of every page, and the text outside the pages. A page-level change that the
    comparison of meaning reported excuses the opening tags of that page's diagram and mxGraphModel, nothing else."""
    (before, rest_before), (after, rest_after) = cell_text(original_path.read_bytes()), cell_text(updated_path.read_bytes())
    was, now = {v: k for k, v in _page_keys(original).items()}, {v: k for k, v in _page_keys(updated).items()}
    found = []
    for key in original["pages"]:
        old, new = before.get(was.get(key), {}), after.get(now.get(key), {})
        for (cell_id, occurrence), text in old.items():
            if (cell_id, occurrence) in new and new[(cell_id, occurrence)] != text and (key, cell_id) not in touched:
                found.append({"page": key, "cell": cell_id})
        if key in now and was.get(key) in rest_before["pages"] and now[key] in rest_after["pages"]:
            if original["pages"][key]["compressed"] != updated["pages"][key]["compressed"]:
                continue  # the page's encoding changed: the comparison of meaning reports that, authorized or not
            part = 1 if (key, None) in touched else 0
            if rest_before["pages"][was[key]][part] != rest_after["pages"][now[key]][part]:
                found.append({"page": key, "cell": AROUND_CELLS})
    if rest_before["file"] != rest_after["file"]:
        found.append({"page": "-", "cell": OUTSIDE_PAGES})
    return found


def _page_keys(document: dict | None) -> dict:
    """Position of a page in its file to its page key; the checker reports that position with every finding."""
    return {page["position"]: key for key, page in document["pages"].items()} if document else {}


def _candidates(recorded: str, manifest_path: Path) -> list[str]:
    """The files a path in a manifest can name: itself when absolute, else that path from the working directory and
    from the manifest's own folder. When both of those exist and differ, the path is ambiguous and names nothing."""
    try:
        if Path(recorded).is_absolute():
            return [os.path.normcase(str(Path(recorded).resolve()))]
        found = []
        for base in (Path.cwd(), manifest_path.resolve().parent):
            candidate = (base / recorded).resolve()
            if os.path.normcase(str(candidate)) not in [name for name, _ in found]:
                found.append((os.path.normcase(str(candidate)), candidate.exists()))
        existing = [name for name, exists in found if exists]
        return [] if len(existing) > 1 else existing or [name for name, _ in found]
    except (OSError, ValueError):
        return []


def _same_file(recorded: str, given: Path, manifest_path: Path) -> bool:
    """Whether a path a manifest records names the file given."""
    try:
        return os.path.normcase(str(given.resolve())) in _candidates(recorded, manifest_path)
    except (OSError, ValueError):
        return False


def _in_place(source: str, target: str, manifest_path: Path) -> bool:
    """Whether two recorded paths are one file, however each is spelt."""
    return source == target or bool(set(_candidates(source, manifest_path)) & set(_candidates(target, manifest_path)))


def path_problems(manifest: dict, manifest_path: Path, original: Path, updated: Path | None,
                  restart: bool = False) -> list[str]:
    """Reasons the files given are not the files the manifest was approved for."""
    source, target = manifest["source_diagram"], manifest["target_diagram"]
    reasons = []
    accepted = [source["path"]]
    kept = source.get("original") if isinstance(source.get("original"), dict) else {}
    in_place = _in_place(source["path"], target["path"], manifest_path)
    for name, recorded in (("source_diagram", source["path"]), ("target_diagram", target["path"])):
        if not _candidates(recorded, manifest_path):
            reasons.append(f"{name}.path '{recorded}' names one file from the working directory and another beside "
                           "the manifest; run from the folder the manifest's paths start at, or write absolute paths")
    copy = kept.get("kept_copy") if isinstance(kept.get("kept_copy"), str) and kept["kept_copy"].strip() else None
    if in_place and updated is not None:  # after an edit in place the original is the kept copy, never the result
        accepted = [copy] if copy else []  # kept as a git revision: any scratch file with the recorded sha256
    elif in_place and copy:  # before it, the file itself or the copy already taken of it
        accepted.append(copy)
    if updated is None and in_place and copy and _same_file(copy, original, manifest_path):
        # The kept copy stands in for the file to edit, so that file must still be the approved version or an
        # earlier result of this same manifest, which only a caller that verified it may say (restart).
        current = [Path(c) for c in _candidates(source["path"], manifest_path) if Path(c).is_file()]
        drifted = [c for c in current if digest_of_file(c) != source.get("sha256")]
        if drifted and not restart:
            reasons.append(f"{source['path']} is no longer the version the manifest was approved for; preflight "
                           "that file, not its kept copy")
    if accepted and not any(_same_file(p, original, manifest_path) for p in accepted):
        reasons.append(f"ORIGINAL is {original}, but the manifest was approved for {' or '.join(accepted)} "
                       "(source_diagram.path, or source_diagram.original.kept_copy for an edit in place)")
    if updated is not None and not _same_file(target["path"], updated, manifest_path):
        reasons.append(f"UPDATED is {updated}, but the manifest was approved for writing {target['path']} "
                       "(target_diagram.path): the comparison must read the file the edit produced")
    return reasons


def align_pages(original: dict, updated: dict) -> dict:
    """The updated document with each page that has no usable id keyed as the original's page of the same name.

    A page is identified by its diagram id. Only a page without a unique id falls back to its name, when one page
    without an id carries that name in each file, and to its position last. Without this, adding or removing a page
    in front of such a page would compare each later page with its neighbour."""
    def positional(document: dict) -> dict:
        return {k: p for k, p in document["pages"].items() if k.startswith("#")}

    old, new = positional(original), positional(updated)
    old_names, new_names = Counter(p["name"] for p in old.values()), Counter(p["name"] for p in new.values())
    by_name = {p["name"]: k for k, p in old.items() if old_names[p["name"]] == 1}
    rekey = {k: by_name[p["name"]] for k, p in new.items() if new_names[p["name"]] == 1 and p["name"] in by_name}
    if all(k == v for k, v in rekey.items()):
        return updated
    taken = set(rekey.values()) | (updated["pages"].keys() - new.keys())
    pages: dict[str, dict] = {}
    for key, page in updated["pages"].items():
        new_key = rekey.get(key, key)
        if key in new and key not in rekey:
            if new_key in taken:  # its position is the key of another, matched page: this one is new here
                new_key = f"#new-{page['position']}"
            while new_key in taken:
                new_key += "+"
            taken.add(new_key)
        pages[new_key] = dict(page, key=new_key)
    return dict(updated, pages=pages)


def baseline(original: Path, updated: Path, index, before_doc: dict | None = None, after_doc: dict | None = None) -> dict:
    """Findings of check_drawio.py on both files: unchanged, introduced or raised by the update, and resolved.

    A finding is matched by page key, found from the page's position in its file, so an authorized page rename
    does not make an old finding look new and two pages that share a name are never mistaken for each other.
    """
    def findings(path: Path, document: dict | None) -> Counter:
        report = check_drawio.check(path, index, strict=False)
        keys = _page_keys(document)
        return Counter((kind[:-1], keys.get(item.get("page_number"), item["page"]), item["cell"], item["message"])
                       for kind in ("errors", "warnings") for item in report[kind])

    def rows(counter: Counter) -> list[dict]:
        return [{"severity": s, "page": p, "cell": c, "message": msg, "count": n}
                for (s, p, c, msg), n in sorted(counter.items(), key=lambda kv: tuple(str(x) for x in kv[0]))]

    before = findings(original, before_doc)
    try:
        after = findings(updated, after_doc)
    except (ET.ParseError, ValueError, RecursionError) as exc:
        return {"existing": rows(before), "introduced": [{"severity": "error", "page": None, "cell": None,
                                                         "message": f"the updated file cannot be checked: {exc}",
                                                         "count": 1}], "resolved": []}
    return {"existing": rows(before & after), "introduced": rows(after - before), "resolved": rows(before - after)}


def load_index():
    catalog = json.loads((HERE / "icon_catalog.json").read_text(encoding="utf-8"))
    preferences = json.loads((HERE / "icon_preferences.json").read_text(encoding="utf-8"))
    return check_drawio.Index(catalog, preferences)


def _manifest(path: Path) -> tuple[dict, list[str]]:
    try:
        return read_manifest(path)
    except OSError as exc:
        raise NotRun(f"the manifest {path} cannot be read: {exc}") from exc


def _repair_keys(manifest: dict, problems: list[str]) -> dict:
    if problems:
        return {}
    return {(i.get("page"), i["class"]): i for i in manifest["authorized_structural_repairs"]}


def run_diff(original_path: Path, updated_path: Path, manifest_path: Path | None, meaning_only: bool = False) -> dict:
    """Compare UPDATED with ORIGINAL under the manifest. `meaning_only` lists cells whose text was rewritten without
    a change of meaning as a note instead of failing on them: for a file that draw.io itself saved."""
    if original_path.resolve() == updated_path.resolve():
        raise NotRun("ORIGINAL and UPDATED are the same file; keep a copy of the original before an edit in place")
    manifest, problems = (None, []) if manifest_path is None else _manifest(manifest_path)
    try:
        original = read_document(original_path)
    except (ET.ParseError, ValueError, RecursionError) as exc:
        if manifest and not problems and any(r["class"] == "unparseable_xml"
                                             for r in manifest["authorized_structural_repairs"]):
            raise NotRun(f"the original cannot be parsed ({exc}), so an unparseable_xml repair cannot be compared; "
                         "run check_drawio.py on the result and report that the repair was not diff-verified") from exc
        raise NotRun(f"the original file {original_path} cannot be read: {exc}") from exc
    except (OSError, UnicodeDecodeError) as exc:
        raise NotRun(f"the original file {original_path} cannot be read: {exc}") from exc
    report: dict = {"original": original["path"], "original_sha256": original["sha256"], "updated": str(updated_path),
                    "manifest": None if manifest_path is None else str(manifest_path)}
    if manifest is not None:
        reasons = gate(manifest, problems, original, _repair_keys(manifest, problems))
        if not problems:
            reasons += path_problems(manifest, manifest_path, original_path, updated_path)
        if not problems and manifest["approval_status"] != "APPROVED":
            reasons.append(f"the manifest is {manifest['approval_status']}, not APPROVED: an edit to an existing "
                           "diagram needs an approved manifest first")
        if reasons:
            raise NotRun(*reasons)
        report["operation"] = manifest["operation"]
    try:
        updated = read_document(updated_path)
    except (ET.ParseError, ValueError, RecursionError) as exc:
        report.update({"result": "FAIL", "failures": [f"the updated file cannot be parsed: {exc}"], "changes": [],
                       "counts": {}, "not_applied": [], "unused": [], "baseline": None})
        return report
    except (OSError, UnicodeDecodeError) as exc:
        raise NotRun(f"the updated file {updated_path} cannot be read: {exc}") from exc
    report["updated_sha256"] = updated["sha256"]
    updated = align_pages(original, updated)
    report.update(compare(original, updated, manifest))
    report["baseline"] = baseline(original_path, updated_path, load_index(), original, updated)
    # Hiding a cell is the one authorized change the checker itself reports: that finding is the change, not a defect.
    hidden = {(c["page"], c["cell"]) for c in report["changes"]
              if c["classification"] == "AUTHORIZED" and c["change"].startswith("visibility changed")}
    report["baseline"]["authorized"] = [f for f in report["baseline"]["introduced"]
                                        if (f["page"], f["cell"]) in hidden and f["message"].startswith("hidden cell")]
    report["baseline"]["introduced"] = [f for f in report["baseline"]["introduced"] if f not in report["baseline"]["authorized"]]
    touched = {(c["page"], c["cell"]) for c in report["changes"]}
    report["rewritten"] = rewritten_cells(original_path, updated_path, original, updated, touched)
    report["meaning_only"] = meaning_only
    failures = []
    unexpected = report["counts"].get("UNEXPECTED", 0)
    if unexpected:
        failures.append(f"{unexpected} unexpected change(s)")
    if report["rewritten"] and not meaning_only:
        failures.append(f"the text of {len(report['rewritten'])} cell(s) the manifest does not name was written again "
                        "with no change of meaning (formatting, attribute order, quoting, indentation or line "
                        "endings): the file was re-serialized, not edited; restore those cells from the original")
    if report["not_applied"]:
        failures.append(f"{len(report['not_applied'])} authorized change(s) are not in the updated file")
    if report["baseline"]["introduced"]:
        failures.append(f"{len(report['baseline']['introduced'])} validation finding(s) introduced or raised by the update")
    report["failures"] = failures
    if manifest is None:
        report["result"] = NOT_RUN
        report["failures"] = ["no manifest was given, so the differences are listed and not classified"]
    else:
        report["result"] = "FAIL" if failures else "PASS"
    return report


def _preflight_unparseable(original_path: Path, manifest_path: Path, manifest: dict, problems: list[str],
                           error: Exception) -> dict:
    """The one edit that may begin without a cell inventory: an approved unparseable_xml REPAIR of exactly this file."""
    digest = digest_of_file(original_path)
    reasons = list(problems)
    if not problems:
        if not any(r["class"] == "unparseable_xml" for r in manifest["authorized_structural_repairs"]):
            reasons.append(f"the original cannot be parsed ({error}); only a REPAIR whose manifest lists unparseable_xml "
                           "in authorized_structural_repairs may edit it")
        if manifest["source_diagram"]["sha256"] != digest:
            reasons.append("the manifest was written for a different version of the original; draft and approve it again")
        if _in_place(manifest["source_diagram"]["path"], manifest["target_diagram"]["path"], manifest_path):
            reasons.append("a file that cannot be parsed is repaired into a new file, never in place")
        reasons += path_problems(manifest, manifest_path, original_path, None)
    status = manifest.get("approval_status") if isinstance(manifest, dict) else None
    blocked = list(reasons)
    if not problems and status != "APPROVED":
        blocked.append(f"the manifest is {status}; show the user what will change and wait for approval")
    return {"original": str(original_path), "original_sha256": digest, "manifest": str(manifest_path),
            "operation": manifest.get("operation"), "approval_status": status,
            "manifest_sha256": None if problems else digest_of_manifest(json.loads(
                manifest_path.read_text(encoding="utf-8-sig"))), "reasons": blocked, "baseline": [],
            "note": "the original cannot be parsed, so the repair cannot be compared afterwards: write a new file, run "
                    "check_drawio.py on it and report that the repair was not diff-verified",
            "result": NOT_RUN if reasons else ("PASS" if not blocked else "FAIL")}


def run_preflight(original_path: Path, manifest_path: Path, restart: bool = False) -> dict:
    """Whether the edit may begin. `restart` is for an editor that starts an edit in place again from the kept copy,
    after it has verified that the file's present content is an earlier result inside the same manifest."""
    manifest, problems = _manifest(manifest_path)
    try:
        original = read_document(original_path)
    except (ET.ParseError, ValueError, RecursionError) as exc:
        return _preflight_unparseable(original_path, manifest_path, manifest, problems, exc)
    except (OSError, UnicodeDecodeError) as exc:
        raise NotRun(f"the original file {original_path} cannot be read: {exc}") from exc
    reasons = gate(manifest, problems, original, _repair_keys(manifest, problems))
    if not problems:
        reasons += path_problems(manifest, manifest_path, original_path, None, restart)
    repairs = _repair_keys(manifest, problems)
    for key, page in original["pages"].items():
        if "compressed_page" in page["unsafe"] and (key, "compressed_page") not in repairs:
            reasons.append(f"page '{key}' of the original is compressed; decode it first, as a REPAIR whose manifest "
                           "lists it in authorized_structural_repairs")
    blocked = list(reasons)
    status = manifest.get("approval_status") if isinstance(manifest, dict) else None
    if not problems and status != "APPROVED":
        blocked.append(f"the manifest is {status}; show the user what will change and wait for approval")
    report = {"original": original["path"], "original_sha256": original["sha256"], "manifest": str(manifest_path),
              "operation": manifest.get("operation"), "approval_status": status,
              "manifest_sha256": None if problems else digest_of_manifest(json.loads(
                  manifest_path.read_text(encoding="utf-8-sig"))), "reasons": blocked,
              "baseline": baseline(original_path, original_path, load_index(), original, original)["existing"]}
    if reasons:
        report["result"] = NOT_RUN
    else:
        report["result"] = "PASS" if not blocked else "FAIL"
    return report


def run_inventory(path: Path) -> dict:
    try:
        document = read_document(path)
    except (ET.ParseError, ValueError, RecursionError) as exc:
        raise NotRun(f"the diagram file {path} cannot be parsed: {exc}",
                     f"sha256: {digest_of_file(path)} (for the source_diagram of an unparseable_xml REPAIR manifest)") from exc
    except (OSError, UnicodeDecodeError) as exc:
        raise NotRun(f"the diagram file {path} cannot be read: {exc}") from exc
    pages = []
    for key, page in document["pages"].items():
        cells = [{"id": cid, "kind": "edge" if c["edge"] else "vertex" if c["vertex"] else "layer"
                  if c["parent"] == "0" else "root" if cid == "0" else "other", "parent": c["parent"],
                  "source": c["source"], "target": c["target"],
                  "label": check_drawio.label_text(c["label"])[:60]} for cid, c in page["cells"].items()]
        pages.append({"id": key, "name": page["name"], "compressed": page["compressed"], "unsafe": page["unsafe"],
                      "problem": page["problem"], "cells": cells})
    return {"file": document["path"], "sha256": document["sha256"], "pages": pages,
            "baseline": baseline(path, path, load_index(), document, document)["existing"]}


def render_diff(report: dict) -> str:
    lines = [f"original: {report['original']} (sha256 {report['original_sha256']})", f"updated: {report['updated']}",
             f"manifest: {report['manifest'] or 'none'}"]
    if report.get("operation"):
        lines.append(f"operation: {report['operation']}")
    counts = report.get("counts", {})
    lines.append(f"changes: {len(report['changes'])}" + (" (" + ", ".join(
        f"{k} {counts[k]}" for k in ("AUTHORIZED", "DEPENDENT", "UNEXPECTED", "UNCLASSIFIED") if k in counts) + ")"
        if counts else ""))
    for change in report["changes"]:
        reason = f": {change['reason']}" if change["reason"] else ""
        lines.append(f"  {change['classification']:<11} [{change['page']}] {change['cell'] or '-'}: {change['change']}{reason}")
    lines.append(f"authorized and not applied: {len(report['not_applied'])}")
    lines += [f"  {item}" for item in report["not_applied"]]
    if report["unused"]:
        lines.append(f"authorized and unchanged (not a failure): {len(report['unused'])}")
        lines += [f"  {item}" for item in report["unused"]]
    base = report.get("baseline")
    if base:
        lines.append(f"baseline: {len(base['existing'])} existing finding(s) unchanged, {len(base['introduced'])} "
                     f"introduced or raised, {len(base['resolved'])} resolved")
        for name in ("introduced", "authorized", "existing"):
            lines += [f"  {name} {item['severity']} [{item['page']}] {item['cell'] or '-'}: {item['message']}"
                      for item in base.get(name, [])]
    rewritten = report.get("rewritten") or []
    if rewritten:
        lines.append(f"rewritten text, meaning unchanged: {len(rewritten)} cell(s)"
                     + (" (listed, not failed: --meaning-only)" if report.get("meaning_only") else ""))
        lines += [f"  REWRITTEN   [{item['page']}] {item['cell'] or '-'}" for item in rewritten[:20]]
        if len(rewritten) > 20:
            lines.append(f"  and {len(rewritten) - 20} more")
    lines += [f"failure: {item}" for item in report["failures"]]
    lines.append(f"result: {report['result']}")
    return "\n".join(lines)


def render_preflight(report: dict) -> str:
    lines = [f"original: {report['original']} (sha256 {report['original_sha256']})", f"manifest: {report['manifest']}",
             f"operation: {report['operation']}", f"approval_status: {report['approval_status']}",
             f"manifest_sha256: {report['manifest_sha256'] or 'not computed'}",
             f"baseline: {len(report['baseline'])} existing finding(s)"]
    lines += [f"  existing {item['severity']} [{item['page']}] {item['cell'] or '-'}: {item['message']}"
              for item in report["baseline"]]
    lines += [f"blocked: {reason}" for reason in report["reasons"]]
    if report.get("note"):
        lines.append(f"note: {report['note']}")
    lines.append("result: " + {"PASS": "PASS: the edit may begin", "FAIL": "FAIL: do not edit yet"}.get(
        report["result"], f"{NOT_RUN}: do not edit"))
    return "\n".join(lines)


def render_inventory(report: dict) -> str:
    lines = [f"file: {report['file']}", f"sha256: {report['sha256']}"]
    for page in report["pages"]:
        flags = "".join(f" [{flag}]" for flag in page["unsafe"]) + (f" [{page['problem']}]" if page["problem"] else "")
        lines.append(f"page id={page['id']} name='{page['name']}' cells={len(page['cells'])}{flags}")
        for cell in page["cells"]:
            ends = f" {cell['source'] or '?'} -> {cell['target'] or '?'}" if cell["kind"] == "edge" else ""
            lines.append(f"  {cell['kind']:<6} {cell['id']} parent={cell['parent']}{ends} '{cell['label']}'")
    lines.append(f"baseline: {len(report['baseline'])} existing finding(s)")
    lines += [f"  {item['severity']} [{item['page']}] {item['cell'] or '-'}: {item['message']}" for item in report["baseline"]]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("files", nargs="*", metavar="FILE")
    parser.add_argument("--manifest")
    parser.add_argument("--preflight", action="store_true")
    parser.add_argument("--inventory", action="store_true")
    parser.add_argument("--digest", metavar="MANIFEST")
    parser.add_argument("--meaning-only", action="store_true",
                        help="list cells whose text was rewritten without a change of meaning; do not fail on them")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    modes = sum([args.preflight, args.inventory, bool(args.digest)])
    if modes > 1:
        parser.error("use one of --preflight, --inventory and --digest")
    try:
        if args.digest:
            _manifest(Path(args.digest))  # refuses a file that is not a JSON object
            print(digest_of_manifest(json.loads(Path(args.digest).read_text(encoding="utf-8-sig"))))
            return 0
        if args.inventory:
            if len(args.files) != 1:
                parser.error("--inventory takes one .drawio file")
            report = run_inventory(Path(args.files[0]))
            print(json.dumps(report, indent=2) if args.json else render_inventory(report))
            return 0
        if args.preflight:
            if len(args.files) != 1 or not args.manifest:
                parser.error("--preflight takes ORIGINAL and --manifest")
            report = run_preflight(Path(args.files[0]), Path(args.manifest))
            print(json.dumps(report, indent=2) if args.json else render_preflight(report))
            return {"PASS": 0, "FAIL": 1}.get(report["result"], 2)
        if len(args.files) != 2:
            parser.error("give ORIGINAL and UPDATED")
        report = run_diff(Path(args.files[0]), Path(args.files[1]), Path(args.manifest) if args.manifest else None,
                          args.meaning_only)
    except NotRun as exc:
        if args.json:
            print(json.dumps({"result": NOT_RUN, "reasons": exc.reasons}, indent=2))
        else:
            print("\n".join([f"not run: {reason}" for reason in exc.reasons] + [f"result: {NOT_RUN}"]))
        return 2
    except Exception as exc:  # noqa: BLE001 - the catalog beside this script, or a defect: never exit 1 without a comparison
        reason = f"{type(exc).__name__}: {exc}"
        if args.json:
            print(json.dumps({"result": NOT_RUN, "reasons": [reason]}, indent=2))
        else:
            print(f"not run: {reason}\nresult: {NOT_RUN}")
        return 2
    print(json.dumps(report, indent=2) if args.json else render_diff(report))
    return {"PASS": 0, "FAIL": 1}.get(report["result"], 2)


if __name__ == "__main__":
    sys.exit(main())
