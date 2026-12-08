#!/usr/bin/env python3
"""Apply targeted edits to an existing .drawio file, changing only the text of the cells the edits name.

  python edit_drawio.py --manifest MANIFEST --edits EDITS             apply the edits and verify the result
  python edit_drawio.py --manifest MANIFEST --edits EDITS --dry-run   show the text that would change; write nothing

The editor never regenerates a diagram. It reads the original as bytes, finds the exact span of each cell an edit
names, and rewrites that span only: one attribute value, one geometry element, one list of waypoints, one inserted
or removed cell. Every other byte of the file is carried over as it is: ids, order, indentation, line endings,
comments, the other pages and layers, and every cell no edit names.

It writes only on these terms:

  1. MANIFEST is an approved change manifest for exactly this original; the semantic-diff validator's preflight
     (diff_drawio.py --preflight, shipped by the diagram-validation-and-evidence skill) must pass first.
  2. The edits always start from the original, so a corrected EDITS file replaces an earlier attempt and never
     piles onto it. For an edit in place the original is copied to the manifest's kept_copy before the first write.
  3. After writing, the validator compares the original with the result. If any change is UNEXPECTED, an
     authorized change is missing, or a validation finding was introduced, the result is withdrawn: the target is
     put back as it was and the exit status is 1.

EDITS is a JSON object {"edits": [...]} or a bare list. Each edit names an "op", a "page" (the page id that
diff_drawio.py --inventory prints) and, for a cell, a "cell" id:

  set_label       value                                 the label (the wrapper's label when the cell has one)
  set_style       style | set {key: value}, remove []   the whole style, or single keys in place (null value: a bare token)
  set_geometry    x, y, width, height                   any of them; null removes the attribute
  set_parent      parent                                move the cell into another container or layer
  set_endpoints   source, target                        either; null detaches that end
  set_waypoints   points [[x, y], ...]                  replace the edge's waypoints; [] removes them
  set_visibility  visible true|false                    show or hide a cell or a layer
  move_cell       after ID | before ID                  drawing order only
  add_cell        xml, after ID (optional)              insert one mxCell, object or UserObject element
  delete_cell                                           remove one cell (list its edges and label cells too)
  rename_page     name
  add_page        id, name, after PAGE (optional)       a new page holding only the two root cells
  remove_page
  set_id          occurrence, new_id                    REPAIR: give a duplicate id a new id
  add_root_cells                                        REPAIR: restore the missing cells 0 and 1
  decode_page                                           REPAIR: store a compressed page as inline XML

Exit status: 0 the edit was written and passed the semantic diff (or a dry run finished), 1 the result failed the
semantic diff and was withdrawn, 2 EDIT_NOT_APPLIED (nothing was written: the reasons are printed).

Standard library only. A DOCTYPE or an entity declaration is refused.
"""
from __future__ import annotations

import argparse
import base64
import difflib
import hashlib
import importlib.util
import json
import os
import re
import shutil
import sys
import tempfile
import zlib
from collections import Counter
from pathlib import Path
from urllib.parse import unquote
from xml.parsers import expat

sys.dont_write_bytecode = True  # loading the validator must not leave a bytecode cache in its skill folder
HERE = Path(__file__).resolve().parent
VALIDATOR = HERE.parent.parent / "diagram-validation-and-evidence" / "scripts" / "diff_drawio.py"
NOT_APPLIED = "EDIT_NOT_APPLIED"
OPENING = re.compile(r"<[^/!?][^<>]*(?<!/)>")  # a start tag that is not an empty-element tag
MAX_EDITS_BYTES = 2 * 1024 * 1024
MAX_DECODED_BYTES = 64 * 1024 * 1024
MAX_FILE_BYTES = 64 * 1024 * 1024
MAX_EDITS = 500  # every edit scans the file again, so the work is bounded by edits times file size
CELL_CONTENT = ("mxGeometry", "mxPoint", "Array", "mxRectangle")  # what an added cell may contain
WRAPPERS = ("object", "UserObject")
GEOMETRY_KEYS = ("x", "y", "width", "height")
ATTRIBUTE = re.compile(rb"""(\s+)([^\s=/>"']+)(\s*=\s*)("[^"]*"|'[^']*')""")
BOM = b"\xef\xbb\xbf"


class NotApplied(Exception):
    """The edit could not be applied; nothing was written."""

    def __init__(self, *reasons: str) -> None:
        super().__init__("; ".join(reasons))
        self.reasons = list(reasons)


class Node:
    """One element and where its text is: [start, open_end) is the start tag, [close_start, end) the end tag."""

    __slots__ = ("name", "attrs", "start", "open_end", "close_start", "end", "children")

    def __init__(self, name: str, attrs: dict, start: int, open_end: int) -> None:
        self.name, self.attrs, self.start, self.open_end = name, attrs, start, open_end
        self.close_start = self.end = open_end
        self.children: list[Node] = []

    @property
    def empty(self) -> bool:
        return self.close_start == self.open_end == self.end

    def child(self, name: str, **attrs: str) -> "Node | None":
        return next((c for c in self.children if c.name == name and all(c.attrs.get(k) == v for k, v in attrs.items())),
                    None)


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
    raise NotApplied("a tag is not closed")


def scan(data: bytes) -> Node:
    """The element tree of the file with the byte span of every element."""
    parser = expat.ParserCreate()
    top: list[Node] = []
    stack: list[Node] = []

    def refuse(*_: object) -> None:
        raise NotApplied("the file has a DOCTYPE or an entity declaration, which is refused")

    def start(name: str, attrs: dict) -> None:
        begin = parser.CurrentByteIndex
        node = Node(name, attrs, begin, _tag_end(data, begin))
        (stack[-1].children if stack else top).append(node)
        stack.append(node)

    def end(_name: str) -> None:
        node = stack.pop()
        if data[node.open_end - 2:node.open_end] != b"/>":
            node.close_start = parser.CurrentByteIndex
            node.end = _tag_end(data, node.close_start)

    parser.StartElementHandler = start
    parser.EndElementHandler = end
    parser.StartDoctypeDeclHandler = refuse
    parser.EntityDeclHandler = refuse
    try:
        parser.Parse(data, True)
    except expat.ExpatError as exc:
        raise NotApplied(f"the XML is not well formed: {exc}") from exc
    return top[0]


def pages_of(top: Node) -> dict[str, dict]:
    """Pages by the key diff_drawio.py uses: the diagram id when one page has it, else '#N' by position."""
    if top.name == "mxGraphModel":
        diagrams: list[tuple[Node | None, Node | None]] = [(None, top)]
    elif top.name == "mxfile":
        diagrams = [(d, d.child("mxGraphModel")) for d in top.children if d.name == "diagram"]
    else:
        raise NotApplied(f"the root element is <{top.name}>, not <mxfile>")
    ids = Counter(d.attrs.get("id") for d, _ in diagrams if d is not None and d.attrs.get("id"))
    pages: dict[str, dict] = {}
    for number, (diagram, model) in enumerate(diagrams, 1):
        page_id = diagram.attrs.get("id") if diagram is not None else None
        key = page_id if page_id and ids[page_id] == 1 and not page_id.startswith("#") else f"#{number}"
        root = model.child("root") if model is not None else None
        cells: list[tuple[str | None, Node, Node]] = []  # id, outer element, the mxCell itself
        for element in (root.children if root is not None else []):
            if element.name == "mxCell":
                cells.append((element.attrs.get("id"), element, element))
            elif element.name in WRAPPERS and element.child("mxCell") is not None:
                cells.append((element.attrs.get("id"), element, element.child("mxCell")))
        pages[key] = {"key": key, "diagram": diagram, "model": model, "root": root, "cells": cells}
    return pages


def quote(value: str) -> bytes:
    """An attribute value in double quotes, escaped as draw.io writes it."""
    if not isinstance(value, str):
        raise NotApplied(f"an attribute value must be text, not {type(value).__name__}")
    text = value.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")
    text = text.replace("\r", "&#13;").replace("\n", "&#10;").replace("\t", "&#9;")
    return b'"' + text.encode("utf-8") + b'"'


def with_attribute(tag: bytes, name: str, value: str | None) -> bytes:
    """A start tag with one attribute set, added at the end, or (value None) removed; the rest is untouched."""
    wanted = name.encode("utf-8")
    for match in ATTRIBUTE.finditer(tag):
        if match.group(2) == wanted:
            if value is None:
                return tag[:match.start()] + tag[match.end():]
            return tag[:match.start(4)] + quote(value) + tag[match.end(4):]
    if value is None:
        return tag
    close = len(tag) - (2 if tag.endswith(b"/>") else 1)
    head = tag[:close].rstrip()
    return head + b" " + wanted + b"=" + quote(value) + tag[len(head):]


def number(value: object, what: str) -> str:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value != value or value in (
            float("inf"), float("-inf")):
        raise NotApplied(f"{what} must be a number")
    try:
        return str(int(value)) if float(value).is_integer() else repr(float(value))
    except OverflowError as exc:
        raise NotApplied(f"{what} is too large to be a coordinate") from exc


class Document:
    """The file's bytes and the edits made to them so far."""

    def __init__(self, data: bytes) -> None:
        try:
            data.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise NotApplied(f"the file is not UTF-8: {exc}") from exc
        self.data = data
        self.newline = b"\r\n" if b"\r\n" in data else b"\n"
        self.multiline = b"\n" in data.strip()
        self.pages = pages_of(scan(data))

    # --- text helpers -------------------------------------------------------------------------------------------
    def replace(self, start: int, end: int, text: bytes) -> None:
        self.data = self.data[:start] + text + self.data[end:]
        self.pages = pages_of(scan(self.data))

    def indent(self, position: int) -> bytes:
        """The whitespace that starts the line `position` is on, when nothing else precedes it on that line."""
        begin = position
        while begin > 0 and self.data[begin - 1] in (32, 9):
            begin -= 1
        return self.data[begin:position] if begin == 0 or self.data[begin - 1] == 10 else b""

    def unit(self, outer: bytes, inner: bytes) -> bytes:
        return inner[len(outer):] if inner.startswith(outer) and len(inner) > len(outer) else b"  "

    def lead(self, position: int) -> int:
        """Where the whitespace in front of `position` starts. An element and the whitespace in front of it are one
        unit of text: the semantic diff compares them together, so an edit removes or inserts whole units."""
        while position > 0 and self.data[position - 1] in (32, 9, 10, 13):
            position -= 1
        return position

    def cut(self, start: int, end: int) -> None:
        """Remove [start, end) with the whitespace in front of it, so that what follows keeps its own."""
        self.replace(self.lead(start), end, b"")

    def block(self, xml: str, indent: bytes, unit: bytes) -> bytes:
        """A fragment laid out like its neighbours: one element per line as given, indented by its depth."""
        lines, depth = [], 0
        for line in (raw.strip() for raw in xml.strip().splitlines()):
            if not line:
                continue
            closes_first = line.startswith("</")
            depth -= 1 if closes_first else 0
            lines.append(indent + unit * max(depth, 0) + line.encode("utf-8"))
            depth += len(OPENING.findall(line)) - (line.count("</") - (1 if closes_first else 0))
        return self.newline.join(lines)

    # --- lookups ------------------------------------------------------------------------------------------------
    def page(self, edit: dict) -> dict:
        key = edit.get("page")
        if not isinstance(key, str) or key not in self.pages:
            raise NotApplied(f"page '{key}' is not in the file (pages: {', '.join(self.pages)})")
        return self.pages[key]

    def content(self, edit: dict) -> dict:
        page = self.page(edit)
        if page["root"] is None:
            raise NotApplied(f"page '{page['key']}' has no inline cells (it is compressed or damaged); repair it first")
        return page

    def find(self, edit: dict, field: str = "cell", occurrence: int = 1) -> tuple[Node, Node]:
        page = self.content(edit)
        cell_id = edit.get(field)
        if not isinstance(cell_id, str) or not cell_id:
            raise NotApplied(f"'{field}' must name a cell id")
        found = [(outer, cell) for found_id, outer, cell in page["cells"] if found_id == cell_id]
        if not found:
            raise NotApplied(f"cell '{cell_id}' is not on page '{page['key']}'")
        if occurrence == 1 and len(found) > 1:
            raise NotApplied(f"cell id '{cell_id}' occurs {len(found)} times on page '{page['key']}'; repair that first")
        if not 1 <= occurrence <= len(found):
            raise NotApplied(f"cell '{cell_id}' has no occurrence {occurrence} on page '{page['key']}'")
        return found[occurrence - 1]

    def set_tag_attribute(self, node: Node, name: str, value: str | None) -> None:
        self.replace(node.start, node.open_end, with_attribute(self.data[node.start:node.open_end], name, value))

    # --- operations ---------------------------------------------------------------------------------------------
    def set_label(self, edit: dict) -> None:
        outer, cell = self.find(edit)
        if not isinstance(edit.get("value"), str):
            raise NotApplied("set_label needs a text 'value'")
        if outer is not cell:
            self.set_tag_attribute(outer, "label", edit["value"])
        else:
            self.set_tag_attribute(cell, "value", edit["value"])

    def set_style(self, edit: dict) -> None:
        _, cell = self.find(edit)
        if isinstance(edit.get("style"), str) and "set" not in edit and "remove" not in edit:
            self.set_tag_attribute(cell, "style", edit["style"])
            return
        changes, removals = edit.get("set", {}), edit.get("remove", [])
        if "style" in edit or not isinstance(changes, dict) or not isinstance(removals, list) or not (changes or removals):
            raise NotApplied("set_style needs either 'style' (the whole style) or 'set' and/or 'remove' (single keys)")
        parts = cell.attrs.get("style", "").split(";")
        trailing = bool(parts) and parts[-1] == "" and len(parts) > 1
        if trailing:
            parts.pop()
        if parts == [""]:
            parts = []

        def key_of(part: str) -> str:
            return part.split("=", 1)[0]

        for key in removals:
            parts = [p for p in parts if key_of(p) != key]
        for key, value in changes.items():
            if not isinstance(key, str) or not key or ";" in key or "=" in key or (
                    value is not None and (not isinstance(value, str) or ";" in value)):
                raise NotApplied(f"set_style: '{key}' needs a text value without ';', or null for a bare token")
            entry = key if value is None else f"{key}={value}"
            for index, part in enumerate(parts):
                if key_of(part) == key:
                    parts[index] = entry
                    break
            else:
                parts.append(entry)
        self.set_tag_attribute(cell, "style", ";".join(parts) + (";" if trailing or not cell.attrs.get("style") else ""))

    def set_geometry(self, edit: dict) -> None:
        given = [k for k in GEOMETRY_KEYS if k in edit]
        if not given:
            raise NotApplied("set_geometry needs at least one of x, y, width, height")
        for key in given:
            _, cell = self.find(edit)
            geometry = cell.child("mxGeometry")
            if geometry is None:
                raise NotApplied(f"cell '{edit['cell']}' has no mxGeometry to change")
            self.set_tag_attribute(geometry, key, None if edit[key] is None else number(edit[key], key))

    def set_parent(self, edit: dict) -> None:
        _, cell = self.find(edit)
        parent = edit.get("parent")
        page = self.content(edit)
        if not isinstance(parent, str) or parent not in {found_id for found_id, _, _ in page["cells"]}:
            raise NotApplied(f"parent '{parent}' is not a cell on page '{page['key']}'")
        if parent == edit["cell"]:
            raise NotApplied("a cell cannot be its own parent")
        self.set_tag_attribute(cell, "parent", parent)

    def set_endpoints(self, edit: dict) -> None:
        ends = [k for k in ("source", "target") if k in edit]
        if not ends:
            raise NotApplied("set_endpoints needs 'source' and/or 'target'")
        page = self.content(edit)
        known = {found_id for found_id, _, _ in page["cells"]}
        for end in ends:
            _, cell = self.find(edit)
            if cell.attrs.get("edge") != "1":
                raise NotApplied(f"cell '{edit['cell']}' is not an edge")
            if edit[end] is not None and not isinstance(edit[end], str):
                raise NotApplied(f"{end} must be a cell id or null")
            if edit[end] is not None and edit[end] not in known:
                raise NotApplied(f"{end} '{edit[end]}' is not a cell on page '{page['key']}'")
            self.set_tag_attribute(cell, end, edit[end])

    def set_waypoints(self, edit: dict) -> None:
        _, cell = self.find(edit)
        points = edit.get("points")
        if cell.attrs.get("edge") != "1":
            raise NotApplied(f"cell '{edit['cell']}' is not an edge")
        if not isinstance(points, list) or any(not isinstance(p, list) or len(p) != 2 for p in points):
            raise NotApplied("set_waypoints needs 'points': a list of [x, y] pairs")
        geometry = cell.child("mxGeometry")
        if geometry is None:
            raise NotApplied(f"edge '{edit['cell']}' has no mxGeometry")
        existing = geometry.child("Array", **{"as": "points"})
        outer = self.indent(geometry.start)
        inner = outer + self.unit(self.indent(cell.start), outer)
        rows = [f'<mxPoint x="{number(x, "x")}" y="{number(y, "y")}" />'.encode() for x, y in points]
        if self.multiline:
            deeper = inner + self.unit(outer, inner)
            array = self.newline.join([b'<Array as="points">'] + [deeper + row for row in rows] + [inner + b"</Array>"])
        else:
            array = b'<Array as="points">' + b"".join(rows) + b"</Array>"
        if existing is not None:
            if points:
                self.replace(existing.start, existing.end, array)
            else:
                self.cut(existing.start, existing.end)
        elif not points:
            return
        elif geometry.empty:
            head = self.data[geometry.start:geometry.open_end - 2].rstrip() + b">"
            if self.multiline:
                text = head + self.newline + inner + array + self.newline + outer + b"</mxGeometry>"
            else:
                text = head + array + b"</mxGeometry>"
            self.replace(geometry.start, geometry.end, text)
        else:
            line = geometry.close_start - len(self.indent(geometry.close_start))
            if self.multiline and (line != geometry.close_start or self.data[line - 1] == 10):
                self.replace(line, line, inner + array + self.newline)
            else:
                self.replace(geometry.close_start, geometry.close_start, array)

    def set_visibility(self, edit: dict) -> None:
        _, cell = self.find(edit)
        if not isinstance(edit.get("visible"), bool):
            raise NotApplied("set_visibility needs 'visible': true or false")
        self.set_tag_attribute(cell, "visible", None if edit["visible"] else "0")

    def _place(self, edit: dict, text: bytes, page: dict) -> None:
        """Insert an element's text after or before the cell the edit names, or as the last cell of the page."""
        if isinstance(edit.get("before"), str):
            outer, _ = self.find(edit, "before")
            begin = self.lead(outer.start)  # the new element takes a copy of the whitespace the named cell has
            self.replace(begin, begin, self.data[begin:outer.start] + text)
            return
        if isinstance(edit.get("after"), str):
            outer, _ = self.find(edit, "after")
        elif page["root"].children:
            outer = page["root"].children[-1]
        else:
            raise NotApplied(f"page '{page['key']}' has no cells to insert beside; restore its root cells first")
        self.replace(outer.end, outer.end, (self.newline + self.indent(outer.start) if self.multiline else b"") + text)

    def _indent_for(self, edit: dict, page: dict) -> bytes:
        for field in ("before", "after"):
            if isinstance(edit.get(field), str):
                return self.indent(self.find(edit, field)[0].start)
        return self.indent(page["root"].children[-1].start) if page["root"].children else b""

    def add_cell(self, edit: dict) -> None:
        page = self.content(edit)
        xml = edit.get("xml")
        if not isinstance(xml, str) or not xml.strip():
            raise NotApplied("add_cell needs 'xml': one mxCell, object or UserObject element")
        fragment = xml.strip().encode("utf-8")
        top = scan(fragment)
        if top.end != len(fragment) or top.start != 0:
            raise NotApplied("add_cell: 'xml' must be exactly one element")
        if top.name != "mxCell" and not (top.name in WRAPPERS and top.child("mxCell") is not None):
            raise NotApplied("add_cell: 'xml' must be an mxCell, or an object or UserObject that wraps one")
        cell = top if top.name == "mxCell" else top.child("mxCell")
        if top.name in WRAPPERS and len(top.children) != 1:
            raise NotApplied("add_cell: an object or UserObject wraps exactly one mxCell and nothing else")
        if top.name in WRAPPERS and "id" in cell.attrs:
            raise NotApplied("add_cell: the id belongs on the object or UserObject, not on the mxCell inside it")
        inside = list(cell.children)
        while inside:  # one approved addition is one cell: nothing with an id of its own may ride along
            node = inside.pop()
            if node.name not in CELL_CONTENT:
                raise NotApplied(f"add_cell: an added cell may contain only {', '.join(CELL_CONTENT)}, not <{node.name}>; "
                                 "add another cell with its own edit")
            inside += node.children
        new_id = top.attrs.get("id")
        if not new_id:
            raise NotApplied("add_cell: the new cell needs an id")
        if new_id in {found_id for found_id, _, _ in page["cells"]}:
            raise NotApplied(f"add_cell: id '{new_id}' already exists on page '{page['key']}'")
        indent = self._indent_for(edit, page)  # _place indents the first line; the block indents the rest
        unit = self.unit(self.indent(page["root"].start), indent)
        self._place(edit, self.block(xml, indent, unit)[len(indent):] if self.multiline else fragment, page)

    def delete_cell(self, edit: dict) -> None:
        outer, _ = self.find(edit)
        if edit["cell"] in ("0", "1"):
            raise NotApplied("the root cells 0 and 1 are never deleted")
        self.cut(outer.start, outer.end)

    def move_cell(self, edit: dict) -> None:
        if not isinstance(edit.get("after"), str) and not isinstance(edit.get("before"), str):
            raise NotApplied("move_cell needs 'after' or 'before': the id of a cell on the same page")
        if edit.get("after") == edit.get("cell") or edit.get("before") == edit.get("cell"):
            raise NotApplied("move_cell: a cell cannot be moved beside itself")
        outer, _ = self.find(edit)
        text = self.data[outer.start:outer.end]
        self.cut(outer.start, outer.end)
        self._place(edit, text, self.content(edit))

    def rename_page(self, edit: dict) -> None:
        page = self.page(edit)
        if page["diagram"] is None or not isinstance(edit.get("name"), str) or not edit["name"]:
            raise NotApplied("rename_page needs a 'name', and a file whose pages are diagram elements")
        self.set_tag_attribute(page["diagram"], "name", edit["name"])

    def add_page(self, edit: dict) -> None:
        new_id, name = edit.get("id"), edit.get("name")
        diagrams = [p["diagram"] for p in self.pages.values() if p["diagram"] is not None]
        if not diagrams:
            raise NotApplied("add_page needs a file whose pages are diagram elements")
        if not isinstance(new_id, str) or not new_id or new_id.startswith("#") or not isinstance(name, str) or not name:
            raise NotApplied("add_page needs an 'id' that does not start with '#', and a 'name'")
        if any(d.attrs.get("id") == new_id for d in diagrams):
            raise NotApplied(f"add_page: a page with id '{new_id}' already exists")
        reference = self.page({"page": edit["after"]})["diagram"] if "after" in edit else diagrams[-1]
        indent = self.indent(reference.start)
        head = b"<diagram id=" + quote(new_id) + b" name=" + quote(name) + b">"
        lines = [head, b"  <mxGraphModel>", b"    <root>", b'      <mxCell id="0" />', b'      <mxCell id="1" parent="0" />',
                 b"    </root>", b"  </mxGraphModel>", b"</diagram>"]
        if self.multiline:
            text = self.newline + self.newline.join(indent + line for line in lines)
        else:
            text = b"".join(line.strip() for line in lines)
        self.replace(reference.end, reference.end, text)

    def remove_page(self, edit: dict) -> None:
        page = self.page(edit)
        if page["diagram"] is None or len(self.pages) < 2:
            raise NotApplied("remove_page cannot remove the only page")
        self.cut(page["diagram"].start, page["diagram"].end)

    def set_id(self, edit: dict) -> None:
        occurrence, new_id = edit.get("occurrence", 1), edit.get("new_id")
        if isinstance(occurrence, bool) or not isinstance(occurrence, int):
            raise NotApplied("set_id: 'occurrence' is a whole number, counted from 1")
        outer, _ = self.find(edit, occurrence=occurrence) if occurrence != 1 else self._first(edit)
        page = self.content(edit)
        if not isinstance(new_id, str) or not new_id or new_id in {found_id for found_id, _, _ in page["cells"]}:
            raise NotApplied(f"set_id: 'new_id' must be an id that is not yet on page '{page['key']}'")
        self.set_tag_attribute(outer, "id", new_id)

    def _first(self, edit: dict) -> tuple[Node, Node]:
        page = self.content(edit)
        found = [(outer, cell) for found_id, outer, cell in page["cells"] if found_id == edit.get("cell")]
        if not found:
            raise NotApplied(f"cell '{edit.get('cell')}' is not on page '{page['key']}'")
        return found[0]

    def add_root_cells(self, edit: dict) -> None:
        page = self.content(edit)
        root = page["root"]
        ids = {found_id for found_id, _, _ in page["cells"]}
        if {"0", "1"} <= ids:
            raise NotApplied(f"page '{page['key']}' already has the root cells 0 and 1")
        if root.empty:
            raise NotApplied(f"page '{page['key']}' has an empty <root/>; that file needs an unparseable_xml style repair by hand")
        first = root.children[0] if root.children else None
        indent = self.indent(first.start) if first is not None else self.indent(root.start) + b"  "
        missing = [b'<mxCell id="0" />'] if "0" not in ids else []
        missing += [b'<mxCell id="1" parent="0" />'] if "1" not in ids else []
        if "0" in ids:  # only cell 1 is missing: it follows cell 0
            zero = self._first({"page": page["key"], "cell": "0"})[0]
            self.replace(zero.end, zero.end, (self.newline + indent if self.multiline else b"") + missing[0])
            return
        joiner = self.newline + indent if self.multiline else b""
        if first is not None:
            self.replace(first.start, first.start, joiner.join(missing) + joiner)
        else:
            self.replace(root.open_end, root.open_end, joiner + joiner.join(missing))

    def decode_page(self, edit: dict) -> None:
        page = self.page(edit)
        diagram = page["diagram"]
        if diagram is None or diagram.children or diagram.empty:
            raise NotApplied(f"page '{page['key']}' is not a compressed page")
        inner = self.data[diagram.open_end:diagram.close_start]
        packed = inner.strip()
        begin = diagram.open_end + inner.index(packed) if packed else diagram.open_end
        try:
            inflater = zlib.decompressobj(-15)
            raw = inflater.decompress(base64.b64decode(packed, validate=True), MAX_DECODED_BYTES)
            if inflater.unconsumed_tail:
                raise NotApplied("the compressed page is larger than this editor decodes")
            text = unquote(raw.decode("utf-8"), errors="strict").encode("utf-8")
        except (ValueError, zlib.error, UnicodeDecodeError) as exc:
            raise NotApplied(f"page '{page['key']}' could not be decoded: {exc}") from exc
        if scan(text).name != "mxGraphModel":
            raise NotApplied(f"page '{page['key']}' does not decode to an mxGraphModel")
        self.replace(begin, begin + len(packed), text)  # the whitespace around the page's content stays


OPERATIONS = ("set_label", "set_style", "set_geometry", "set_parent", "set_endpoints", "set_waypoints", "set_visibility",
              "move_cell", "add_cell", "delete_cell", "rename_page", "add_page", "remove_page", "set_id",
              "add_root_cells", "decode_page")
KNOWN_KEYS = {"op", "page", "cell", "value", "style", "set", "remove", "x", "y", "width", "height", "parent", "source",
              "target", "points", "visible", "after", "before", "xml", "name", "id", "occurrence", "new_id", "note"}


def read_edits(path: Path) -> list[dict]:
    try:
        data = path.read_bytes()
    except OSError as exc:
        raise NotApplied(f"the edits file {path} cannot be read: {exc}") from exc
    if len(data) > MAX_EDITS_BYTES:
        raise NotApplied(f"the edits file is larger than {MAX_EDITS_BYTES // 1048576} MB")
    try:
        loaded = json.loads(data.decode("utf-8-sig"))
    except (UnicodeDecodeError, json.JSONDecodeError, RecursionError) as exc:
        raise NotApplied(f"the edits file is not valid JSON: {exc}") from exc
    edits = loaded.get("edits") if isinstance(loaded, dict) else loaded
    if not isinstance(edits, list) or not edits:
        raise NotApplied('the edits file needs a non-empty list of edits ({"edits": [...]})')
    if len(edits) > MAX_EDITS:
        raise NotApplied(f"the edits file has {len(edits)} edits; one run applies at most {MAX_EDITS}")
    for number_, edit in enumerate(edits, 1):
        if not isinstance(edit, dict) or edit.get("op") not in OPERATIONS:
            raise NotApplied(f"edit {number_}: 'op' must be one of {', '.join(OPERATIONS)}")
        unknown = sorted(set(edit) - KNOWN_KEYS)
        if unknown:
            raise NotApplied(f"edit {number_} ({edit['op']}): unknown field(s) {', '.join(unknown)}")
    return edits


def apply_edits(data: bytes, edits: list[dict]) -> bytes:
    """The file's bytes after every edit; raises NotApplied, naming the edit, when one cannot be applied."""
    document = Document(data)
    for number_, edit in enumerate(edits, 1):
        try:
            getattr(document, edit["op"])(edit)
        except NotApplied as exc:
            raise NotApplied(*[f"edit {number_} ({edit['op']}): {reason}" for reason in exc.reasons]) from exc
        except (TypeError, ValueError, KeyError, AttributeError, OverflowError) as exc:  # a field of the wrong shape
            raise NotApplied(f"edit {number_} ({edit['op']}): a field has the wrong type or shape "
                             f"({type(exc).__name__}: {exc})") from exc
    return document.data


def load_validator(path: Path):
    """diff_drawio.py from the diagram-validation-and-evidence skill installed beside this one."""
    if not path.is_file():
        raise NotApplied(f"the semantic-diff validator was not found at {path}; an existing diagram is not edited "
                         "without it (pass --validator with the path of diff_drawio.py)")
    try:
        spec = importlib.util.spec_from_file_location("diff_drawio", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    except Exception as exc:  # noqa: BLE001 - any failure to load the validator means the edit cannot be verified
        raise NotApplied(f"the semantic-diff validator at {path} could not be loaded: {exc}") from exc
    return module


def locate(manifest_path: Path, manifest: dict) -> tuple[Path, Path, Path | None]:
    """The source, the target and the kept copy the manifest names, as files on this machine."""
    source, target = manifest.get("source_diagram"), manifest.get("target_diagram")
    if not isinstance(source, dict) or not isinstance(target, dict) or not isinstance(source.get("path"), str) \
            or not isinstance(target.get("path"), str):
        raise NotApplied("the manifest needs source_diagram.path and target_diagram.path")
    bases = [b for b in (Path.cwd(), manifest_path.resolve().parent) if (b / source["path"]).is_file()]
    if not bases:
        raise NotApplied(f"the source diagram {source['path']} was not found from the working directory or beside the manifest")
    if len({str((b / source["path"]).resolve()) for b in bases}) > 1:
        raise NotApplied(f"'{source['path']}' names one file from the working directory and another beside the manifest; "
                         "run from the folder the manifest's paths start at, or write absolute paths")
    base = bases[0]

    def at(recorded: str) -> Path:
        return Path(recorded) if Path(recorded).is_absolute() else base / recorded

    kept = source.get("original", {}).get("kept_copy") if isinstance(source.get("original"), dict) else None
    return at(source["path"]), at(target["path"]), at(kept) if isinstance(kept, str) and kept.strip() else None


def changed_lines(before: bytes, after: bytes) -> list[str]:
    old = before.decode("utf-8").splitlines(keepends=True)
    new = after.decode("utf-8").splitlines(keepends=True)
    return [line.rstrip("\r\n") for line in difflib.unified_diff(old, new, "original", "result", n=1)]


def write_atomically(path: Path, data: bytes) -> None:
    """Replace the file's content in one step. A link is followed, so the file it names is the one written."""
    path = path.resolve() if path.exists() else path
    handle, name = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(handle, "wb") as stream:
            stream.write(data)
        if path.is_file():
            shutil.copymode(path, name)
        os.replace(name, path)
    except BaseException:
        if os.path.exists(name):
            os.unlink(name)
        raise


def run(manifest_path: Path, edits_path: Path, validator_path: Path, dry_run: bool) -> dict:
    validator = load_validator(validator_path)
    edits = read_edits(edits_path)
    try:
        manifest = json.loads(manifest_path.read_bytes().decode("utf-8-sig"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, RecursionError) as exc:
        raise NotApplied(f"the manifest {manifest_path} cannot be read: {exc}") from exc
    if not isinstance(manifest, dict):
        raise NotApplied("the manifest is not a JSON object")
    source, target, kept = locate(manifest_path, manifest)
    in_place = source.resolve() == target.resolve()
    if in_place and kept is None:
        raise NotApplied("an edit in place needs source_diagram.original.kept_copy: the editor compares the result "
                         "with that copy (write to a new file, or name a kept copy)")
    recorded = manifest["source_diagram"].get("sha256")
    original, restart, verified = source, False, None
    if in_place:
        # A kept copy that is not the manifest's original is stale: found here, before anything is written.
        if kept.resolve() == source.resolve():
            raise NotApplied(f"the kept copy {kept} is the diagram itself; name another file for the copy")
        if kept.exists() and not kept.is_file():
            raise NotApplied(f"the kept copy {kept} exists and is not a file")
    try:
        if in_place and kept.is_file() and validator.digest_of_file(kept) != recorded:
            raise NotApplied(f"the kept copy {kept} is not the original this manifest names (its sha256 differs): it is "
                             "left from other work; move it away, or name another kept copy in a new manifest")
        if in_place and kept.is_file() and validator.digest_of_file(kept) == recorded \
                and validator.digest_of_file(source) != recorded:
            # The file was changed after its copy was kept. Only an earlier result of this same manifest may be
            # replaced; anything else is someone's work, and the edits would silently discard it.
            verified = source.read_bytes()  # the earlier result as it is checked now; only these bytes are replaced
            if validator.run_diff(kept, source, manifest_path)["result"] != "PASS":
                raise NotApplied(f"{source} was changed outside this manifest since its kept copy was made; restore it "
                                 f"from {kept}, or draft and approve a new manifest")
            original, restart = kept, True  # the edits start from the original, never from an earlier attempt
        preflight = validator.run_preflight(original, manifest_path, restart)
    except validator.NotRun as exc:
        raise NotApplied(*[f"preflight: {reason}" for reason in exc.reasons]) from exc
    approved = preflight["result"] == "PASS"
    if preflight["result"] == validator.NOT_RUN or (not approved and not dry_run):
        raise NotApplied(*[f"preflight: {reason}" for reason in preflight["reasons"]])
    if original.stat().st_size > MAX_FILE_BYTES:
        raise NotApplied(f"{original} is larger than {MAX_FILE_BYTES // 1048576} MB")
    before = original.read_bytes()
    if hashlib.sha256(before.replace(b"\r\n", b"\n")).hexdigest() != recorded:
        raise NotApplied(f"{original} changed after it was checked against the manifest; nothing was written")
    after = apply_edits(before, edits)
    report = {"manifest": str(manifest_path), "edits": len(edits), "original": str(original), "target": str(target),
              "operations": [f"{e['op']} {e.get('page', '')}/{e.get('cell', e.get('id', '-'))}" for e in edits],
              "text_diff": changed_lines(before, after), "approved": approved}
    if dry_run:
        report.update({"result": "DRY_RUN", "written": False})
        return report
    if after == before:
        raise NotApplied("the edits change nothing")
    previous = target.read_bytes() if target.is_file() else None
    if in_place and previous != (verified if restart else before):
        # In place, the only bytes this run may replace are the ones it checked: the original, or the earlier result.
        raise NotApplied(f"{target} changed while the edits were being prepared; nothing was written")
    if target.exists() and not target.is_file():
        raise NotApplied(f"the target {target} exists and is not a file")
    if not in_place and previous is not None and previous != after:
        # Something is already at the target. Only an earlier result of this same manifest may be replaced.
        try:
            earlier = validator.run_diff(original, target, manifest_path)["result"]
        except validator.NotRun:
            earlier = None
        if earlier != "PASS":
            raise NotApplied(f"the target {target} already exists and is not a result of this manifest; move it away, "
                             "or name another target in a new manifest")
    made_copy = False

    def withdraw() -> None:
        """Put the target back exactly as it was, and take away a kept copy this run made."""
        if previous is None:
            target.unlink(missing_ok=True)
        else:
            write_atomically(target, previous)
        if made_copy:
            kept.unlink(missing_ok=True)

    # Last look before writing: a file that changed while this run was working is not this run's to replace.
    if (target.read_bytes() if target.is_file() else None) != previous:
        raise NotApplied(f"the target {target} changed while the edits were being prepared; nothing was written")
    if in_place and kept.exists() and (not kept.is_file() or validator.digest_of_file(kept) != recorded):
        raise NotApplied(f"the kept copy {kept} changed while the edits were being prepared; nothing was written")
    try:
        if in_place and not kept.is_file():
            write_atomically(kept, before)
            made_copy = True
        target.parent.mkdir(parents=True, exist_ok=True)
        write_atomically(target, after)
        try:
            diff = validator.run_diff(kept if in_place else original, target, manifest_path)
            failures, rendered = diff["failures"], validator.render_diff(diff)
            passed = diff["result"] == "PASS"
        except validator.NotRun as exc:
            failures, rendered, passed = exc.reasons, "\n".join(f"not run: {r}" for r in exc.reasons), False
    except BaseException as exc:  # an interrupt or an error of any kind: no unverified result is left behind
        withdraw()
        if isinstance(exc, Exception):
            raise NotApplied(f"the edit could not be verified and was withdrawn ({type(exc).__name__}: {exc}); the target "
                             "is as it was before this run") from exc
        raise
    if not passed:
        withdraw()
    report.update({"result": "PASS" if passed else "FAIL", "written": passed, "failures": failures,
                   "semantic_diff": rendered, "kept_copy": str(kept) if in_place else None})
    return report


def render(report: dict) -> str:
    lines = [f"manifest: {report['manifest']}", f"original: {report['original']}", f"target: {report['target']}",
             f"edits: {report['edits']}"]
    lines += [f"  {item}" for item in report["operations"]]
    changed = sum(1 for line in report["text_diff"] if line[:1] in "+-" and line[:3] not in ("+++", "---"))
    lines.append(f"text lines added or removed: {changed}")
    if report["result"] == "DRY_RUN":
        lines += report["text_diff"]
        lines.append("manifest approved: " + ("yes" if report["approved"] else "no; the edit will not be written until it is"))
        lines.append("result: DRY_RUN (nothing was written)")
        return "\n".join(lines)
    lines += ["semantic diff:"] + ["  " + line for line in report["semantic_diff"].splitlines()]
    if report["result"] == "PASS":
        lines.append(f"result: PASS (written to {report['target']})")
    else:
        lines.append("result: FAIL (the result was withdrawn; the target is as it was before this run)")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--edits", required=True)
    parser.add_argument("--validator", default=str(VALIDATOR), help="path of diff_drawio.py")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        report = run(Path(args.manifest), Path(args.edits), Path(args.validator), args.dry_run)
    except NotApplied as exc:
        if args.json:
            print(json.dumps({"result": NOT_APPLIED, "reasons": exc.reasons}, indent=2))
        else:
            print("\n".join([f"not applied: {reason}" for reason in exc.reasons] + [f"result: {NOT_APPLIED}"]))
        return 2
    except Exception as exc:  # noqa: BLE001 - whatever a malformed input provokes, the answer is "not applied"
        reasons = [f"{type(exc).__name__}: {exc}"]
        if args.json:
            print(json.dumps({"result": NOT_APPLIED, "reasons": reasons}, indent=2))
        else:
            print(f"not applied: {reasons[0]}\nresult: {NOT_APPLIED}")
        return 2
    print(json.dumps(report, indent=2) if args.json else render(report))
    return {"PASS": 0, "DRY_RUN": 0}.get(report["result"], 1)


if __name__ == "__main__":
    sys.exit(main())
