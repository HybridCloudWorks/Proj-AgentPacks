#!/usr/bin/env python3
"""Static visual-quality checks for a .drawio architecture diagram (AWS, Azure, Google Cloud or mixed). Read-only.

Nothing is rendered: every finding is what the stored geometry and styles prove, and the output says so
("render: not inspected (static check only)"). Text that draw.io lays out when it draws (label width, wrapped lines,
the route of an edge without waypoints) is not measured. Structure and icon currency are check_drawio.py's job
(duplicate ids, dangling edges, legacy or recoloured icons); this script does not repeat them.

Layout modes (budget of provider icons on one page): COMPACT 12, STANDARD 25, DETAILED 40.
The mode is the one requested, else the one recorded in the file (a layoutMode attribute on an object or UserObject
element, first in document order), else the one inferred from the densest page. An existing diagram keeps its mode
unless another is requested.

Rules, always:
  V-ICON-ASPECT  error    an icon stretched out of its palette proportions (aspect=fixed or an AWS resourceIcon)
  V-ICON-SIZE    warning  icons of more than one size on a page (longest side; boundary title icons are not counted)
  V-OVERLAP      error    two sibling shapes, neither a container, whose boxes intersect
  V-OUTSIDE      error    a shape that extends beyond its parent container
  V-GAP          warning  two sibling icons closer than 20 px
  V-GRID         warning  a shape with neither its edge nor its centre on the 10 px grid, on either axis
  V-FONT         error below 8, warning below 10: fontSize of a labelled cell
  V-LEGEND       warning  two or more edge appearances on a page and no legend
  V-EDGE-THROUGH warning  a horizontal or vertical run between two explicit waypoints that crosses another shape
Rules, by mode:
  V-DENSITY      warning  more icons on a page than the mode's budget
  V-MODE-FONT    warning  COMPACT: fontSize from 10 to below 12 on a labelled cell (below 10 is V-FONT)
  V-FLOW-LABEL   warning  DETAILED: an attached edge with no label
  V-MATRIX       warning  DETAILED: 8 or more attached edges and no communication matrix named in the file

Usage: python check_visual.py FILE [--mode COMPACT|STANDARD|DETAILED] [--baseline ORIGINAL] [--strict] [--json]
       python check_visual.py --select-mode [FILE] [--requested MODE] [--audience TEXT] [--json]
       python check_visual.py --matrix FILE [--page KEY] [--json]
  --baseline     a finding ORIGINAL also has is "existing" and never fails; only "introduced" findings count
                 the edit is judged in ORIGINAL's mode unless --mode is given
  --strict       any finding fails, not only errors
  --select-mode  print the layout mode and why: requested, recorded, inferred, from the audience, or the default
  --matrix       print the communication matrix; protocol and port are read only from edge labels
  --checker      path of check_drawio.py (default: the diagram-validation-and-evidence skill beside this skill)
Exit status: 0 PASS; 1 FAIL; 2 VISUAL_CHECK_NOT_RUN: a file or the checker could not be read or parsed.
This script never writes a file.
"""
from __future__ import annotations

import argparse
import html
import importlib.util
import json
import math
import re
import sys
import xml.etree.ElementTree as ET  # nosec B405 - types and ParseError only; parsing goes through the checker's parse_xml
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_CHECKER = HERE.parent.parent / "diagram-validation-and-evidence" / "scripts" / "check_drawio.py"
CHECKER_FUNCTIONS = ("parse_xml", "decode_page", "label_text", "parse_style", "lookup", "Index")
NOT_RUN = "VISUAL_CHECK_NOT_RUN"
RENDER = "not inspected (static check only)"
MAX_FILE_BYTES = 64 * 1024 * 1024

MODES = ("COMPACT", "STANDARD", "DETAILED")
DEFAULT_MODE = "STANDARD"
MODE_ATTRIBUTE = "layoutMode"
DENSITY_BUDGET = {"COMPACT": 12, "STANDARD": 25, "DETAILED": 40}
COMPACT_MIN_FONT = 12
MATRIX_MIN_EDGES = 8
MATRIX_PHRASE = "communication matrix"
# Mode inference, from the densest page: N provider icons, D container nesting depth, P share of labelled flows.
DETAILED_ICONS_ABOVE = 25
DETAILED_MIN_DEPTH = 6
DETAILED_MIN_EDGES = 4
DETAILED_MIN_PROTOCOL_SHARE = 0.5
COMPACT_MAX_ICONS = 10
COMPACT_MAX_DEPTH = 2
AUDIENCE_KEYWORDS = {
    "COMPACT": ("executive", "board", "stakeholder", "overview", "summary"),
    "DETAILED": ("network", "networking", "security engineer", "implementation", "l3", "l4", "runbook", "operations", "detailed"),
}

GRID = 10
GRID_TOLERANCE = 0.01
MIN_ICON_GAP = 20
PIXEL_TOLERANCE = 1.0
FONT_ERROR_BELOW = 8
FONT_WARNING_BELOW = 10
PROVIDERS = ("AWS", "Azure", "Google Cloud")
SEVERITY_ORDER = {"error": 0, "warning": 1}

NOT_STATED = "not stated"
UNATTACHED = "(unattached)"
PROTOCOLS = ("HTTPS", "HTTP", "mTLS", "TLS", "TCP", "UDP", "gRPC", "SSH", "RDP", "SQL", "AMQPS", "AMQP", "MQTT", "DNS",
             "NFS", "SMB", "LDAPS", "LDAP", "ICMP", "BGP", "IPsec", "QUIC", "Kafka", "SMTPS", "SMTP", "SFTP", "FTPS",
             "FTP", "WSS", "WS", "NTP", "SNMP", "IMAPS", "IMAP", "Syslog", "RADIUS", "Kerberos")
_SPELLING = {name.lower(): name for name in PROTOCOLS}
_NAMES = "|".join(sorted(_SPELLING, key=len, reverse=True))
PROTOCOL = re.compile(r"(?<![A-Za-z0-9])(" + _NAMES + r")(?![A-Za-z0-9])", re.IGNORECASE)
# A port is read only where the label states one: a number after a protocol name ("HTTPS 443", "TCP/5432",
# "Kafka (9092)"), after the word port, before /tcp or /udp, or attached to a host ("db.internal:5432",
# "https://api:8443"). A list or a range is kept whole ("80, 443", "8000-8100"). A number that is followed by a unit,
# a letter, "%" or a decimal, a time ("12:30"), a ratio ("1:1"), a CIDR prefix ("/24") and a duration ("Timeout: 30s")
# are not ports.
_PORT = r"\d{1,5}(?:\s*-\s*\d{1,5})?"
# "10,500" is one number with a thousands separator, not two ports: a comma with exactly three digits straight after it,
# the last of them 0, does not continue a list. "80,443" is still a list; "80,110" is read as "not stated".
_LIST = _PORT + r"(?:\s*,(?!\d\d0(?!\d))\s*:?\s*" + _PORT + r")*"
# After a protocol name or the word port, a number is a port only when it ends its phrase. What may follow it is listed
# here, and nothing else may: the end of the label; a closing bracket, a comma, a semicolon or a full stop that ends the
# phrase; "/tcp" or "/udp"; a protocol name in brackets ("TCP/5432 (TLS)"); or, after a space and at most one joining
# word, another protocol name or the word port that is itself not followed by a plain word ("TCP 443 https", "HTTPS 443
# and gRPC 50051"). A number followed by anything else may be counting or measuring it ("Kafka 3 brokers", "UDP 1500
# MTU", "TCP 30 s", "TCP 3 to 5 nodes", "10,000 users", "8000\u20138100"), and no list of words can tell, so it is not
# reported. A list or a range is therefore read whole or not at all. A full stop ends a phrase only at the end of the
# label ("1. TCP 2. UDP" numbers its steps). The protocol name or the word port that follows must itself end its phrase
# or state a number that does ("TCP 3 and UDP 2 flows", "TCP 3 ports" state nothing).
_JOINING = r"to|and|via|over|from|on|in|for|with"
_STOP = r"(?:\s*(?:$|[,;](?!\s*:?\s*\d)|\.(?=\s*$)))"
_NEXT = (r"(?:" + _STOP + r"|\s*[)\]]|(?:\s*[:(]\s*|/\s*|\s+)" + _LIST + r"(?=" + _STOP + r"|\s*[)\]/]"
         r"|\s+(?:" + _JOINING + "|" + _NAMES + r")(?![\w])))")
_END = (r"(?=" + _STOP + r"|\s*[)\]]" + _STOP + r"|\s*/\s*(?:tcp|udp)(?![\w])|\s*\(\s*(?:" + _NAMES + r")\s*\)"
        r"|\s+(?:(?:" + _JOINING + r")\s+)?(?:(?:" + _NAMES + r")(?![\w])" + _NEXT + r"|ports?(?:\s*:)?\s*\d))")
_ATTACHED = r"(?![\w%:]|\.\d|\s*[,-]\s*\d)"  # after host:port, where the form itself says it is a port
PORT_PATTERNS = (
    ("protocol", re.compile(r"(?<![A-Za-z0-9])(" + _NAMES + r")(?:\s*[:(]\s*|/\s*|\s+)(" + _LIST + ")" + _END, re.IGNORECASE)),
    ("port", re.compile(r"(?<![A-Za-z0-9])()ports?(?:\s*:)?\s*(" + _LIST + ")" + _END, re.IGNORECASE)),
    ("transport", re.compile(r"(?<![\w./:,\-])()(\d{1,5})\s*/\s*(?:tcp|udp)(?![A-Za-z0-9])", re.IGNORECASE)),
    # A host is a dotted name whose last part starts with a letter, an IPv4 address, localhost or a bracketed IPv6.
    ("host", re.compile(r"()(?:(?<![\w.\-])(?:(?:[A-Za-z0-9\-]+\.)+[A-Za-z][A-Za-z0-9\-]*|\d{1,3}(?:\.\d{1,3}){3}|localhost)|\])"
                        r"\:(\d{1,5})" + _ATTACHED)),
    ("url", re.compile(r"://()[^\s/:]+:(\d{1,5})" + _ATTACHED)),
)
MAX_PORT = 65535
VERSIONED = ("http", "https", "quic", "tls", "mtls", "smb", "nfs", "snmp", "imap", "ssh", "mqtt", "ldap", "ldaps",
             "kerberos", "ntp")  # "HTTP/2", "TLS 1", "SMB 3", "MQTT 5": a version, not a port
PROTOCOL_VERSIONS = (1, 2, 3, 4, 5)
PORTLESS = ("icmp", "bgp")  # a number after these is a type or an AS number
SQL_YEARS = range(1990, 2050)  # "SQL 2019", "SQL 2019-2022": product versions
# The registered HTTP status codes. 443 is not one, so "HTTPS 443" stays a port.
HTTP_STATUS = (*range(100, 104), *range(200, 209), 226, *range(300, 309), *range(400, 419), *range(421, 427), 428, 429, 431, 451,
               *range(500, 509), 510, 511)
NUMBER = re.compile(r"-?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")  # what draw.io reads as a number, not what Python does


class NotRun(Exception):
    """The check could not be made. Carries the reasons."""

    def __init__(self, *reasons: str) -> None:
        super().__init__("; ".join(reasons))
        self.reasons = list(reasons)


def load_checker(path: Path):
    """check_drawio.py, loaded by path, without leaving a __pycache__ folder behind."""
    previous = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec = importlib.util.spec_from_file_location("check_drawio_for_check_visual", path)
        if spec is None or spec.loader is None:
            raise NotRun(f"the checker {path} cannot be loaded as a Python module")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    except NotRun:
        raise
    except Exception as exc:  # noqa: BLE001  # a missing, unreadable or broken checker: any error means not run
        raise NotRun(f"the checker {path} cannot be loaded: {type(exc).__name__}: {exc}") from exc
    finally:
        sys.dont_write_bytecode = previous
    missing = [name for name in CHECKER_FUNCTIONS if not hasattr(module, name)]
    if missing:
        raise NotRun(f"the checker {path} lacks {', '.join(missing)}: it is not the check_drawio.py this script needs")
    return module


def load_index(checker, checker_path: Path) -> tuple[object, str]:
    """(index, note): the checker's icon index from the catalog beside it. Without a readable catalog the provider of
    an icon is still told from its style; only the palette's proportions are unknown, and the note says so."""
    catalog_path = checker_path.resolve().parent / "icon_catalog.json"
    try:
        return checker.Index(json.loads(catalog_path.read_text(encoding="utf-8")), {}), ""
    except (OSError, ValueError, TypeError, KeyError, IndexError, AttributeError) as exc:
        return checker.Index({}, {}), (f"the icon catalog {catalog_path} could not be read ({type(exc).__name__}): icon "
                                       "proportions are checked for AWS resourceIcon shapes only")


def _number(text: object, default: float | None = None) -> float | None:
    """A finite number, the default when the attribute is absent, None when it is not a number."""
    if text is None:
        return default
    if not NUMBER.fullmatch(str(text).strip()):
        return None
    value = float(str(text))
    return value if math.isfinite(value) else None


def _fmt(value: float) -> str:
    return f"{round(value, 2):g}"


def _cell(checker, element: ET.Element) -> dict | None:
    if element.tag == "mxCell":
        cell, wrapper = element, None
    elif element.tag in ("UserObject", "object") and element.find("mxCell") is not None:
        cell, wrapper = element.find("mxCell"), element
    else:
        return None
    value = wrapper.get("label", "") if wrapper is not None else cell.get("value", "")
    geometry = cell.find("mxGeometry")
    geo = None
    if geometry is not None:
        points = []
        for array in geometry.findall("Array"):
            if array.get("as") == "points":
                points = [(_number(p.get("x"), 0.0), _number(p.get("y"), 0.0)) for p in array.findall("mxPoint")]
        geo = {"x": _number(geometry.get("x"), 0.0), "y": _number(geometry.get("y"), 0.0),
               "width": _number(geometry.get("width")), "height": _number(geometry.get("height")),
               "relative": geometry.get("relative") == "1", "points": points}
    style = cell.get("style", "") or ""
    return {"id": (wrapper if wrapper is not None else cell).get("id"), "parent": cell.get("parent"),
            "label": " ".join(html.unescape(checker.label_text(value)).split()), "style": style,
            "keys": checker.parse_style(style), "vertex": cell.get("vertex") == "1", "edge": cell.get("edge") == "1",
            "source": cell.get("source"), "target": cell.get("target"), "connectable": cell.get("connectable"),
            "geo": geo}


def _ancestors(by_id: dict, cell_id: str) -> list[str]:
    """Parent chain of a cell, nearest first; a loop in the chain ends it."""
    out, seen = [], {cell_id}
    cursor = by_id.get(cell_id)
    while cursor and cursor["parent"] in by_id and cursor["parent"] not in seen:
        out.append(cursor["parent"])
        seen.add(cursor["parent"])
        cursor = by_id[cursor["parent"]]
    return out


def _origin(by_id: dict, chain: list[str]) -> tuple[float, float] | None:
    """Where the coordinates of a cell with this parent chain start: the sum of its vertex ancestors' positions.
    Layers and the root contribute nothing. None when an ancestor's position is not a number."""
    x = y = 0.0
    for key in chain:
        cell = by_id[key]
        geo = cell["geo"]
        if cell["vertex"] and geo and not geo["relative"]:
            if geo["x"] is None or geo["y"] is None:
                return None
            x, y = x + geo["x"], y + geo["y"]
    return x, y


def build_page(checker, index, key: str, name: str, position: int, model: ET.Element, compressed: bool) -> dict:
    """One page: its cells, containers, icons and absolute boxes."""
    cells = [c for c in (_cell(checker, e) for e in list(model.find("root"))) if c is not None and c["id"]]
    by_id: dict[str, dict] = {}
    for cell in cells:
        by_id.setdefault(cell["id"], cell)
    cells = [c for c in cells if by_id[c["id"]] is c]  # a duplicate id is the checker's finding; the first one is read
    children: dict[str, list[dict]] = {}
    for cell in cells:
        if cell["parent"]:
            children.setdefault(cell["parent"], []).append(cell)
    # An edge label is a vertex whose parent is an edge. It is never a shape for the geometry rules.
    labels = {c["id"] for c in cells if c["vertex"] and by_id.get(c["parent"] or "", {}).get("edge")}
    shapes = [c for c in cells if c["vertex"] and not c["edge"] and c["id"] not in labels]
    containers = {c["id"] for c in shapes
                  if c["keys"].get("container") == "1"
                  or any(k["vertex"] and k["id"] not in labels for k in children.get(c["id"], []))}
    chains = {c["id"]: _ancestors(by_id, c["id"]) for c in cells}
    boxes: dict[str, tuple[float, float, float, float]] = {}
    for cell in shapes:
        geo = cell["geo"]
        if not geo or geo["relative"] or geo["x"] is None or geo["y"] is None:
            continue
        if not geo["width"] or not geo["height"] or geo["width"] <= 0 or geo["height"] <= 0:
            continue
        origin = _origin(by_id, chains[cell["id"]])
        if origin is not None:
            boxes[cell["id"]] = (origin[0] + geo["x"], origin[1] + geo["y"], geo["width"], geo["height"])
    # An icon is a shape check_drawio.lookup classifies as an AWS, Azure or Google Cloud icon. AWS group shapes and
    # anything used as a container are boundaries, not icons; embedded and linked images have no provider.
    icons: dict[str, dict] = {}
    for cell in shapes:
        if cell["id"] in containers:
            continue
        found = checker.lookup(cell["keys"], index)
        if found and found.get("provider") in PROVIDERS and found.get("form") != "group":
            icons[cell["id"]] = found
    edges = [c for c in cells if c["edge"]]
    depth = max((1 + sum(1 for a in chains[c] if a in containers) for c in containers), default=0)
    page = {"key": key, "name": name, "position": position, "compressed": compressed, "cells": cells, "by_id": by_id,
            "children": children, "labels": labels, "shapes": shapes, "containers": containers, "chains": chains,
            "boxes": boxes, "icons": icons, "edges": edges, "depth": depth}
    page["attached"] = [e for e in edges if e["source"] in by_id and e["target"] in by_id]
    stated = sum(1 for e in edges if any(flow_of(edge_texts(page, e))))
    page["protocol_share"] = stated / len(edges) if edges else 0.0
    return page


def read_document(path: Path, checker, index) -> dict:
    """Pages of a .drawio file, keyed as diff_drawio.py keys them: the diagram id when it is unique and does not
    start with "#", else "#N" by position. Raises NotRun when the file or one of its pages cannot be read."""
    try:
        if path.stat().st_size > MAX_FILE_BYTES:
            raise NotRun(f"the file {path} is larger than {MAX_FILE_BYTES // 1048576} MB")
        root = checker.parse_xml(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError) as exc:
        raise NotRun(f"the file {path} cannot be read: {exc}") from exc
    except (ET.ParseError, ValueError, RecursionError) as exc:
        raise NotRun(f"the file {path} cannot be parsed: {exc}") from exc
    if root.tag == "mxGraphModel":
        diagrams = [(None, "(bare model)", root, False, "")]
    elif root.tag == "mxfile":
        diagrams = []
        for number, diagram in enumerate(root.findall("diagram"), 1):
            try:
                model, compressed, problem = checker.decode_page(diagram)
            except (ET.ParseError, ValueError, RecursionError) as exc:
                model, compressed, problem = None, True, f"page content could not be read: {exc}"
            diagrams.append((diagram.get("id"), diagram.get("name") or f"Page-{number}", model, compressed, problem))
        if not diagrams:
            raise NotRun(f"the file {path} has no diagram pages")
    else:
        raise NotRun(f"the file {path} cannot be checked: root element is <{root.tag}>, not <mxfile>")
    ids = Counter(d[0] for d in diagrams if d[0])
    pages, reasons, notes = [], [], []
    recorded, invalid = None, []
    for number, (page_id, name, model, compressed, problem) in enumerate(diagrams, 1):
        key = page_id if page_id and ids[page_id] == 1 and not page_id.startswith("#") else f"#{number}"
        if model is None or model.tag != "mxGraphModel" or model.find("root") is None:
            reasons.append(f"page '{key}' ('{name}') of {path} cannot be read: "
                           f"{problem or 'page has no mxGraphModel with a root element'}")
            continue
        if compressed:
            notes.append(f"page '{key}' is compressed; it was decoded in memory for this check")
        for element in list(model.find("root")):
            if element.tag in ("object", "UserObject") and element.get(MODE_ATTRIBUTE) is not None:
                value = element.get(MODE_ATTRIBUTE, "").strip().upper()
                if value not in MODES:
                    invalid.append(f"page '{key}', cell '{element.get('id')}': {MODE_ATTRIBUTE}="
                                   f"'{element.get(MODE_ATTRIBUTE)}' is not one of {', '.join(MODES)}; ignored")
                elif recorded is None:
                    recorded = {"mode": value, "page": key, "cell": element.get("id")}
        pages.append(build_page(checker, index, key, name, number, model, compressed))
    if reasons:
        raise NotRun(*reasons)
    return {"path": str(path), "pages": pages, "recorded": recorded, "invalid_recorded": invalid, "notes": notes}


def _ports(text: str) -> list[str]:
    """The ports of a written list, each a number or a range; an item that is not a valid port drops the whole list."""
    out = []
    for item in text.split(","):
        ends = [int(n) for n in item.replace(":", " ").split("-")]
        if any(not 1 <= n <= MAX_PORT for n in ends) or (len(ends) == 2 and ends[0] >= ends[1]):
            return []
        out.append("-".join(str(n) for n in ends))
    return out


def _all_in(ports: list[str], allowed) -> bool:
    return bool(ports) and all(int(n) in allowed for port in ports for n in port.split("-"))


def _status_class(port: str) -> bool:
    ends = [int(n) for n in port.split("-")]
    return len(ends) == 2 and ends[0] % 100 == 0 and ends[1] == ends[0] + 99 and 100 <= ends[0] <= 500


def flow_of(label: str | list[str]) -> tuple[list[str], list[str]]:
    """(protocols, ports) written in a label, in the order written. Nothing is derived from anything else. A label
    given as several texts (an edge's own text and its label cells) or written on several lines is read one text and
    one line at a time, so a number never joins a protocol name it was not written beside."""
    texts = [label] if isinstance(label, str) else list(label)
    lines = [line for text in texts for line in re.split(r"[\r\n]+", text)]
    protocols: list[str] = []
    found: list[tuple[int, int, int, str]] = []
    for number, line in enumerate(lines):
        for match in PROTOCOL.finditer(line):
            name = _SPELLING[match.group(1).lower()]
            if name not in protocols:
                protocols.append(name)
        for kind, pattern in PORT_PATTERNS:
            for match in pattern.finditer(line):
                ports = _ports(match.group(2))
                name = match.group(1).lower() if kind == "protocol" else ""
                if kind in ("protocol", "port") and line[match.end(2):].lstrip()[:1] in (")", "]"):
                    before = line[:match.start(2)]
                    if before.count("(") + before.count("[") <= before.count(")") + before.count("]"):
                        continue  # "a) TCP 1) UDP 2)": the bracket closes nothing, it numbers a step
                if name in VERSIONED and _all_in(ports, PROTOCOL_VERSIONS):
                    continue  # "HTTP/2", "SMB 2, 3", "NFS 3-4": protocol versions, not ports
                if name in PORTLESS:
                    continue
                if name in ("http", "https") and ports and all(_status_class(p) or _all_in([p], HTTP_STATUS) for p in ports):
                    continue  # "HTTP 404", "HTTP 200, 404", "HTTP 500-599": status codes
                if name == "sql":
                    ports = [p for p in ports if not _all_in([p], SQL_YEARS)]  # "SQL 2019, 1433": a product year, then a port
                found += [(number, match.start(2), place, port) for place, port in enumerate(ports)]
    ports = []
    for *_, value in sorted(found):
        if value not in ports:
            ports.append(value)
    return protocols, ports


def edge_texts(page: dict, edge: dict) -> list[str]:
    """The edge's own text, then the text of each of its label cells, kept apart."""
    return [text for text in [edge["label"]] + [c["label"] for c in page["children"].get(edge["id"], [])
                                                 if c["vertex"] and c["connectable"] == "0"] if text]


def edge_label(page: dict, edge: dict) -> str:
    """The edge's label as written: its own text, then the text of its label cells (connectable="0" vertices whose
    parent is the edge)."""
    return " ".join(edge_texts(page, edge))


def infer_mode(document: dict) -> dict | None:
    """The mode the file's content suggests, from its densest page; None for a file with no shapes and no edges."""
    pages = [p for p in document["pages"] if p["shapes"] or p["edges"]]
    if not pages:
        return None
    page = max(pages, key=lambda p: (len(p["icons"]), len(p["edges"]), -p["position"]))
    icons, depth, edges, share = len(page["icons"]), page["depth"], len(page["edges"]), page["protocol_share"]
    if icons > DETAILED_ICONS_ABOVE or depth >= DETAILED_MIN_DEPTH or (
            edges >= DETAILED_MIN_EDGES and share >= DETAILED_MIN_PROTOCOL_SHARE):
        mode = "DETAILED"
    elif icons <= COMPACT_MAX_ICONS and depth <= COMPACT_MAX_DEPTH and share == 0:
        mode = "COMPACT"
    else:
        mode = "STANDARD"
    return {"mode": mode, "page": page["key"], "icons": icons, "depth": depth, "edges": edges,
            "protocol_share": round(share, 4),
            "reason": f"densest page '{page['key']}' has {icons} provider icon(s), containers nested {depth} deep and "
                      f"{edges} edge(s), {share:.0%} of them with a protocol or port in the label"}


def mode_from_audience(audience: str) -> tuple[str, str]:
    """(mode, keyword) for an audience description; STANDARD when no keyword is recognised, or when the description
    names keywords of both COMPACT and DETAILED."""
    hits = {mode: next((k for k in AUDIENCE_KEYWORDS[mode]
                        if re.search(r"(?<![a-z0-9])" + re.escape(k) + r"(?![a-z0-9])", audience.lower())), "")
            for mode in ("COMPACT", "DETAILED")}
    if hits["COMPACT"] and hits["DETAILED"]:
        return "STANDARD", f"{hits['COMPACT']}' and '{hits['DETAILED']}"
    for mode, keyword in hits.items():
        if keyword:
            return mode, keyword
    return "STANDARD", ""


def _requested(value: str | None) -> str | None:
    if value is None:
        return None
    mode = value.strip().upper()
    if mode not in MODES:
        raise NotRun(f"the requested mode '{value}' is not one of {', '.join(MODES)}")
    return mode


def select_mode(document: dict | None, requested: str | None = None, audience: str | None = None) -> dict:
    """The layout mode and why, in this order: requested, recorded in the file, inferred from the file, from the
    audience, the default. An existing diagram keeps its mode unless one is requested."""
    wanted = _requested(requested)
    recorded = document["recorded"] if document else None
    inferred = infer_mode(document) if document else None
    existing = recorded["mode"] if recorded else inferred["mode"] if inferred else None
    out = {"file": document["path"] if document else None, "recorded_mode": recorded["mode"] if recorded else None,
           "inferred_mode": inferred["mode"] if inferred else None,
           "invalid_recorded": document["invalid_recorded"] if document else [], "changes_mode": False}
    if wanted:
        out.update(mode=wanted, source="requested", reason=f"mode {wanted} was requested")
        if existing and existing != wanted:
            out["changes_mode"] = True
            out["reason"] += (f"; the existing diagram is {existing} ({'recorded' if recorded else 'inferred'}), so "
                              "this changes its mode, which the user must have asked for")
    elif recorded:
        out.update(mode=recorded["mode"], source="recorded",
                   reason=f"{MODE_ATTRIBUTE} is recorded on cell '{recorded['cell']}' of page '{recorded['page']}'; an "
                          "existing diagram keeps its mode unless another is requested")
    elif inferred:
        out.update(mode=inferred["mode"], source="inferred",
                   reason=f"no mode is recorded; inferred from the content: {inferred['reason']}; an existing diagram "
                          "keeps its mode unless another is requested")
    elif audience is not None and audience.strip():
        mode, keyword = mode_from_audience(audience)
        out.update(mode=mode, source="audience",
                   reason=(f"the audience description contains '{keyword}'" + (
                       ", which point to different modes" if mode == "STANDARD" else "")) if keyword
                   else "the audience description names no keyword for COMPACT or DETAILED")
    else:
        out.update(mode=DEFAULT_MODE, source="default", reason=f"{DEFAULT_MODE} is the default for a new diagram")
    return out


def _is_boundary_title_icon(page: dict, cell: dict) -> bool:
    """An icon that titles its boundary: its label is drawn to its right and its parent container has no label of
    its own (the Azure boundary convention). It is sized as a heading, so it is not compared with service icons."""
    parent = page["by_id"].get(cell["parent"] or "")
    return bool(parent and parent["id"] in page["containers"] and not parent["label"]
                and cell["keys"].get("labelPosition") == "right")


def _stretched(cell: dict, found: dict, width: float, height: float) -> str:
    """Why an icon is stretched, or "". An AWS resourceIcon is square. Any other icon is compared with the size
    draw.io's palette gives it (Azure icons are often not square); without that size nothing can be proved."""
    keys = cell["keys"]
    resource_icon = keys.get("shape") == "mxgraph.aws4.resourceIcon"
    if not resource_icon and keys.get("aspect") != "fixed":
        return ""
    if resource_icon:
        if abs(width - height) <= PIXEL_TOLERANCE:
            return ""
        return (f"icon is {_fmt(width)}x{_fmt(height)}: an AWS service icon is square, so it is stretched; set equal "
                "width and height")
    sizes = sorted({(float(e["w"]), float(e["h"])) for e in found.get("entries", [])
                    if isinstance(e.get("w"), (int, float)) and isinstance(e.get("h"), (int, float))
                    and e["w"] > 0 and e["h"] > 0})
    if not sizes:
        return ""
    if any(abs(height - width * h / w) <= PIXEL_TOLERANCE or abs(width - height * w / h) <= PIXEL_TOLERANCE
           for w, h in sizes):
        return ""
    w, h = sizes[0]
    return (f"icon is {_fmt(width)}x{_fmt(height)} with aspect=fixed, but draw.io's palette draws it {_fmt(w)}x{_fmt(h)}: "
            f"it is stretched; keep the proportions (for example {_fmt(width)}x{_fmt(width * h / w)})")


def _name(cell: dict) -> str:
    return f"'{cell['id']}'" + (f" ({cell['label'][:40]})" if cell["label"] else "")


def _appearance(keys: dict) -> tuple[str, str, str]:
    dashed = "1" if keys.get("dashed") == "1" else "0"
    return ((keys.get("strokeColor") or "default").strip().lower(), dashed,
            " ".join(keys.get("dashPattern", "").split()) if dashed == "1" else "")


def _font_size(cell: dict) -> float | None:
    return _number(cell["keys"].get("fontSize")) if cell["label"] and "fontSize" in cell["keys"] else None


def check_page(page: dict, mode: str) -> list[dict]:
    """Findings of one page in one mode."""
    findings: list[dict] = []
    by_id, boxes, containers, icons = page["by_id"], page["boxes"], page["containers"], page["icons"]

    def add(severity: str, cell: str | None, rule: str, message: str, other: str | None = None) -> None:
        findings.append({"severity": severity, "page": page["key"], "cell": cell, "rule": rule, "message": message,
                         "other": other})

    # V-ICON-ASPECT and V-ICON-SIZE
    sizes: dict[str, int] = {}
    for cell in page["shapes"]:
        if cell["id"] not in icons or cell["id"] not in boxes:
            continue
        _, _, width, height = boxes[cell["id"]]
        stretched = _stretched(cell, icons[cell["id"]], width, height)
        if stretched:
            add("error", cell["id"], "V-ICON-ASPECT", stretched)
        if not _is_boundary_title_icon(page, cell):
            sizes[cell["id"]] = round(max(width, height))
    ranked = Counter(sizes.values()).most_common()
    if len(ranked) > 1 and ranked[0][1] > ranked[1][1]:
        for cell_id, size in sizes.items():
            if size != ranked[0][0]:
                add("warning", cell_id, "V-ICON-SIZE", f"icon is {size} px on its longest side; most icons on this page "
                                                       f"are {ranked[0][0]} px. Use one icon size per page")

    # V-OVERLAP and V-GAP, among siblings
    siblings: dict[str, list[dict]] = {}
    for cell in page["shapes"]:
        if cell["id"] in boxes and cell["parent"]:
            siblings.setdefault(cell["parent"], []).append(cell)
    for group in siblings.values():
        for i, first in enumerate(group):
            ax, ay, aw, ah = boxes[first["id"]]
            for second in group[i + 1:]:
                bx, by, bw, bh = boxes[second["id"]]
                gap_x = max(ax - (bx + bw), bx - (ax + aw))  # negative: the projections on the x axis overlap
                gap_y = max(ay - (by + bh), by - (ay + ah))
                both_icons = first["id"] in icons and second["id"] in icons
                if -gap_x > PIXEL_TOLERANCE and -gap_y > PIXEL_TOLERANCE:
                    if first["id"] in containers or second["id"] in containers:
                        continue
                    a_holds_b = ax <= bx + GRID_TOLERANCE and ay <= by + GRID_TOLERANCE and \
                        ax + aw >= bx + bw - GRID_TOLERANCE and ay + ah >= by + bh - GRID_TOLERANCE
                    b_holds_a = bx <= ax + GRID_TOLERANCE and by <= ay + GRID_TOLERANCE and \
                        bx + bw >= ax + aw - GRID_TOLERANCE and by + bh >= ay + ah - GRID_TOLERANCE
                    # One box wholly inside the other: a decorative frame or tile behind a shape, or a text cell on
                    # its background. Neither cell is a container, so the outer one has no children and container=1
                    # is not set on it.
                    if a_holds_b or b_holds_a:
                        continue
                    add("error", second["id"], "V-OVERLAP",
                        f"overlaps {_name(first)} by {_fmt(-gap_x)}x{_fmt(-gap_y)} px; move one of them", first["id"])
                elif both_icons and (gap_x < 0 or gap_y < 0):
                    # Side by side when the projections on the y axis overlap, one above the other when those on
                    # the x axis do; the gap is measured on the other axis.
                    gap = gap_x if gap_y < 0 and gap_x >= -PIXEL_TOLERANCE else gap_y
                    if -PIXEL_TOLERANCE <= gap < MIN_ICON_GAP:
                        add("warning", second["id"], "V-GAP",
                            f"is {_fmt(max(gap, 0))} px from icon {_name(first)} "
                            f"({'side by side' if gap_y < 0 else 'one above the other'}); leave at least "
                            f"{MIN_ICON_GAP} px between icons", first["id"])

    for cell in page["shapes"]:
        cid, geo = cell["id"], cell["geo"]
        # V-OUTSIDE
        parent = cell["parent"] or ""
        if cid in boxes and parent in boxes and by_id[parent]["vertex"]:
            x, y, w, h = boxes[cid]
            px, py, pw, ph = boxes[parent]
            over = {"left": px - x, "top": py - y, "right": (x + w) - (px + pw), "bottom": (y + h) - (py + ph)}
            sides = [f"{side} by {_fmt(amount)} px" for side, amount in over.items() if amount > PIXEL_TOLERANCE]
            if sides:
                add("error", cid, "V-OUTSIDE", f"extends beyond its container {_name(by_id[parent])}: "
                                               f"{', '.join(sides)}; move it inside or enlarge the container")
        # V-GRID
        if geo and not geo["relative"] and geo["x"] is not None and geo["y"] is not None:
            # An icon centred in a grid column has its centre on the grid, not its edge: either is aligned.
            off = [f"{axis}={_fmt(geo[axis])}" for axis, size in (("x", "width"), ("y", "height"))
                   if all(abs(at - GRID * round(at / GRID)) > GRID_TOLERANCE
                          for at in (geo[axis], geo[axis] + (geo[size] or 0) / 2))]
            if off:
                add("warning", cid, "V-GRID", f"{' and '.join(off)} {'is' if len(off) == 1 else 'are'} not on the "
                                              f"{GRID} px grid")

    # V-FONT and V-MODE-FONT
    for cell in page["cells"]:
        if not (cell["vertex"] or cell["edge"]):
            continue
        size = _font_size(cell)
        if size is None:
            continue
        if size < FONT_ERROR_BELOW:
            add("error", cell["id"], "V-FONT", f"fontSize={_fmt(size)} is below {FONT_ERROR_BELOW}: the label cannot be "
                                               "read; raise the font size, do not shrink the text to fit")
        elif size < FONT_WARNING_BELOW:
            add("warning", cell["id"], "V-FONT", f"fontSize={_fmt(size)} is below {FONT_WARNING_BELOW}: the label is "
                                                 "hard to read")
        elif mode == "COMPACT" and size < COMPACT_MIN_FONT:
            add("warning", cell["id"], "V-MODE-FONT", f"fontSize={_fmt(size)} is below {COMPACT_MIN_FONT}, the smallest "
                                                      "size for a COMPACT diagram")

    # V-LEGEND
    appearances = {_appearance(e["keys"]) for e in page["edges"]}
    if len(appearances) >= 2 and not any(c["label"].lower().startswith("legend") for c in page["cells"]):
        add("warning", None, "V-LEGEND", f"edges are drawn in {len(appearances)} different ways (colour or dash) and no "
                                         "cell's label starts with 'Legend': say what each line style means")

    # V-EDGE-THROUGH: only runs between two explicit waypoints are known; draw.io routes the rest when it draws.
    solid = [c for c in page["shapes"] if c["id"] in boxes and c["id"] not in containers]
    backdrops = set()
    for outer in solid:
        ox, oy, ow, oh = boxes[outer["id"]]
        for inner_id, (ix, iy, iw, ih) in boxes.items():
            if inner_id != outer["id"] and ox <= ix and oy <= iy and ox + ow >= ix + iw and oy + oh >= iy + ih:
                backdrops.add(outer["id"])  # a frame or tile drawn behind other shapes: lines cross it by design
                break
    for edge in page["attached"]:
        points = edge["geo"]["points"] if edge["geo"] else []
        if len(points) < 2 or any(x is None or y is None for x, y in points):
            continue
        origin = _origin(by_id, page["chains"][edge["id"]])
        if origin is None:
            continue
        own = {edge["source"], edge["target"]} | set(page["chains"][edge["source"]]) | set(page["chains"][edge["target"]])
        crossed: list[str] = []
        for (x1, y1), (x2, y2) in zip(points, points[1:]):
            x1, y1, x2, y2 = x1 + origin[0], y1 + origin[1], x2 + origin[0], y2 + origin[1]
            horizontal, vertical = abs(y1 - y2) <= GRID_TOLERANCE, abs(x1 - x2) <= GRID_TOLERANCE
            if horizontal == vertical:  # a diagonal run, or two waypoints at one place
                continue
            for cell in solid:
                if cell["id"] in own or cell["id"] in backdrops or cell["id"] in crossed:
                    continue
                bx, by, bw, bh = boxes[cell["id"]]
                left, right, top, bottom = bx + PIXEL_TOLERANCE, bx + bw - PIXEL_TOLERANCE, by + PIXEL_TOLERANCE, \
                    by + bh - PIXEL_TOLERANCE
                if horizontal:
                    hit = top < y1 < bottom and min(x1, x2) < right and max(x1, x2) > left
                else:
                    hit = left < x1 < right and min(y1, y2) < bottom and max(y1, y2) > top
                if hit:
                    crossed.append(cell["id"])
        for cell_id in crossed:
            add("warning", edge["id"], "V-EDGE-THROUGH", "a run between two of its waypoints passes through "
                                                         f"{_name(by_id[cell_id])}; move the waypoints around it")

    # V-DENSITY
    budget = DENSITY_BUDGET[mode]
    if len(icons) > budget:
        add("warning", None, "V-DENSITY", f"{len(icons)} icons on this page; the {mode} budget is {budget}. Split the "
                                          "view into pages or change the layout mode; do not shrink icons or text")
    # V-FLOW-LABEL
    if mode == "DETAILED":
        for edge in page["attached"]:
            if not edge_label(page, edge):
                add("warning", edge["id"], "V-FLOW-LABEL", "protocol and port are not stated; record the flow as "
                                                           "unresolved, do not invent them")
    return findings


def check_document(document: dict, mode: str) -> list[dict]:
    """Findings of every page, then the file-level ones."""
    findings = [f for page in document["pages"] for f in check_page(page, mode)]
    if mode == "DETAILED":
        attached = sum(len(p["attached"]) for p in document["pages"])
        named = any(MATRIX_PHRASE in p["name"].lower() or any(MATRIX_PHRASE in c["label"].lower() for c in p["cells"])
                    for p in document["pages"])
        if attached >= MATRIX_MIN_EDGES and not named:
            findings.append({"severity": "warning", "page": None, "cell": None, "rule": "V-MATRIX",
                             "message": f"{attached} attached edges and no page name or label contains "
                                        f"'{MATRIX_PHRASE}': a DETAILED diagram carries one (check_visual.py --matrix)"})
    return findings


def align_pages(original: dict, updated: dict) -> None:
    """Give each page of the updated document that has no usable id the key of the original's page of the same
    name, when one such page carries that name in each file (as diff_drawio.py does), so a page added in front of it
    does not shift it onto its neighbour. Pages that share a name keep their positional keys."""
    old = {p["key"]: p for p in original["pages"] if p["key"].startswith("#")}
    new = {p["key"]: p for p in updated["pages"] if p["key"].startswith("#")}
    old_names, new_names = Counter(p["name"] for p in old.values()), Counter(p["name"] for p in new.values())
    by_name = {p["name"]: k for k, p in old.items() if old_names[p["name"]] == 1}
    rekey = {k: by_name[p["name"]] for k, p in new.items() if new_names[p["name"]] == 1 and p["name"] in by_name}
    if all(k == v for k, v in rekey.items()):
        return
    taken = set(rekey.values()) | {p["key"] for p in updated["pages"] if not p["key"].startswith("#")}
    for page in updated["pages"]:
        key = page["key"]
        new_key = rekey.get(key, key)
        if key in new and key not in rekey:
            while new_key in taken:
                new_key += "+"
            taken.add(new_key)
        page["key"] = new_key


def _identity(finding: dict) -> tuple:
    """What makes two findings the same one. A finding about a pair of cells is identified by the pair, so that a
    change to the other cell's label does not turn an existing finding into a new one."""
    other = finding.get("other")
    return finding["page"], finding["cell"], finding["rule"], ("cell", other) if other else ("text", finding["message"])


def split_by_baseline(before: list[dict], after: list[dict]) -> dict:
    """Findings as existing (the original has them too), introduced or resolved, compared as multisets."""
    old, new = Counter(_identity(f) for f in before), Counter(_identity(f) for f in after)
    shown = {_identity(f): f for f in before}
    shown.update({_identity(f): f for f in after})  # an existing finding is shown as the updated file words it

    def rows(counter: Counter) -> list[dict]:
        ordered = sorted(counter.items(), key=lambda kv: (SEVERITY_ORDER[shown[kv[0]]["severity"]],) + tuple(
            str(x) for x in kv[0]))
        return [{"severity": shown[k]["severity"], "page": k[0], "cell": k[1], "rule": k[2],
                 "message": shown[k]["message"], "count": n} for k, n in ordered]

    return {"existing": rows(old & new), "introduced": rows(new - old), "resolved": rows(old - new)}


def run_check(path: Path, checker, index, requested: str | None = None, baseline: Path | None = None,
              strict: bool = False, note: str = "") -> dict:
    document = read_document(path, checker, index)
    chosen = select_mode(document, requested)
    original = None
    if baseline is not None:
        if baseline.resolve() == path.resolve():
            raise NotRun("--baseline names the file being checked; give the original it was edited from")
        original = read_document(baseline, checker, index)
        kept = select_mode(original, requested)
        if kept["source"] in ("recorded", "inferred") and not _requested(requested):
            # An existing diagram keeps its mode: the edit is judged by the original's mode, not by what the
            # edited file has grown or shrunk into.
            drift = "" if chosen["mode"] == kept["mode"] else (
                f"; the edited file would be {chosen['mode']} ({chosen['source']}) on its own, which is a change of "
                "mode nobody requested")
            chosen = dict(chosen, mode=kept["mode"], source="baseline", changes_mode=bool(drift),
                          reason=f"the original is {kept['mode']} ({kept['source']}), and an existing diagram keeps "
                                 f"its mode unless another is requested{drift}")
    mode = chosen["mode"]
    report: dict = {"file": document["path"], "mode": mode, "mode_source": chosen["source"],
                    "mode_reason": chosen["reason"], "recorded_mode": chosen["recorded_mode"],
                    "inferred_mode": chosen["inferred_mode"], "changes_mode": chosen["changes_mode"], "strict": strict,
                    "notes": [n for n in [note] + document["notes"] + document["invalid_recorded"] if n]}
    findings = None
    if original is not None:
        align_pages(original, document)
        findings = check_document(document, mode)
        report["baseline"] = dict(split_by_baseline(check_document(original, mode), findings), file=original["path"])
    report["pages"] = [{"key": p["key"], "name": p["name"], "icons": len(p["icons"]), "containers": len(p["containers"]),
                        "edges": len(p["edges"])} for p in document["pages"]]
    report["findings"] = findings if findings is not None else check_document(document, mode)
    report["findings"].sort(key=lambda f: SEVERITY_ORDER[f["severity"]])
    counted = report["baseline"]["introduced"] if baseline is not None else report["findings"]
    errors = sum(f.get("count", 1) for f in counted if f["severity"] == "error")
    warnings = sum(f.get("count", 1) for f in counted if f["severity"] == "warning")
    report["counts"] = {"errors": sum(1 for f in report["findings"] if f["severity"] == "error"),
                        "warnings": sum(1 for f in report["findings"] if f["severity"] == "warning")}
    report["render"] = RENDER
    report["result"] = "FAIL" if errors or (strict and warnings) else "PASS"
    return report


def run_matrix(path: Path, checker, index, page_key: str | None = None) -> dict:
    document = read_document(path, checker, index)
    keys = [p["key"] for p in document["pages"]]
    if page_key is not None and page_key not in keys:
        raise NotRun(f"page '{page_key}' is not in {path} (pages: {', '.join(keys)})")
    rows = []
    for page in document["pages"]:
        if page_key is not None and page["key"] != page_key:
            continue
        for edge in page["edges"]:
            ends = []
            for end in ("source", "target"):
                cell = page["by_id"].get(edge[end] or "")
                ends.append(UNATTACHED if cell is None else cell["label"] or cell["id"])
            start = edge["keys"].get("startArrow", "none") not in ("none", "")
            finish = edge["keys"].get("endArrow", "classic") not in ("none", "")  # draw.io's default end is an arrow
            label = edge_label(page, edge)
            protocols, ports = flow_of(edge_texts(page, edge))
            rows.append({"page": page["key"], "edge": edge["id"], "source": ends[0], "destination": ends[1],
                         "direction": {(False, True): "->", (True, False): "<-", (True, True): "<->"}.get(
                             (start, finish), "--"),
                         "label": label, "protocol": ", ".join(protocols) or NOT_STATED,
                         "port": ", ".join(ports) or NOT_STATED})
    return {"file": document["path"], "pages": keys if page_key is None else [page_key], "rows": rows,
            "notes": document["notes"],
            "basis": "protocol and port are read only from each edge's label; nothing is derived from the services "
                     "at either end", "render": RENDER}


def _line(finding: dict) -> str:
    count = f" (x{finding['count']})" if finding.get("count", 1) > 1 else ""
    return (f"{finding['severity']} [{finding['page'] or '-'}] {finding['cell'] or '-'}: {finding['rule']}: "
            f"{finding['message']}{count}")


def render_check(report: dict) -> str:
    lines = [f"file: {report['file']}", f"mode: {report['mode']} ({report['mode_source']}: {report['mode_reason']})"]
    lines += [f"note: {note}" for note in report["notes"]]
    lines += [f"page {p['key']} '{p['name']}': icons {p['icons']}, containers {p['containers']}, edges {p['edges']}"
              for p in report["pages"]]
    base = report.get("baseline")
    if base:
        lines.append(f"baseline: {base['file']}")
        for group in ("introduced", "existing", "resolved"):
            lines.append(f"{group}: {sum(f['count'] for f in base[group])}")
            lines += [f"  {_line(f)}" for f in base[group]]
    else:
        lines.append(f"findings: {len(report['findings'])} ({report['counts']['errors']} error(s), "
                     f"{report['counts']['warnings']} warning(s))")
        lines += [f"  {_line(f)}" for f in report["findings"]]
    lines.append(f"render: {report['render']}")
    lines.append(f"result: {report['result']}")
    return "\n".join(lines)


def render_selection(report: dict) -> str:
    lines = [f"file: {report['file'] or 'none (new diagram)'}", f"mode: {report['mode']}", f"source: {report['source']}",
             f"reason: {report['reason']}", f"recorded_mode: {report['recorded_mode'] or 'none'}",
             f"inferred_mode: {report['inferred_mode'] or 'none'}",
             f"changes_mode: {'true' if report['changes_mode'] else 'false'}"]
    lines += [f"note: {note}" for note in report["invalid_recorded"]]
    return "\n".join(lines)


def _md(text: str) -> str:
    return " ".join(str(text).split()).replace("|", "\\|") or " "


def render_matrix(report: dict) -> str:
    columns = ("page", "edge", "source", "destination", "direction", "label", "protocol", "port")
    lines = [f"Communication matrix: {report['file']}", ""]
    lines.append("| " + " | ".join(c.capitalize() for c in columns) + " |")
    lines.append("|" + " --- |" * len(columns))
    lines += ["| " + " | ".join(_md(row[c]) for c in columns) + " |" for row in report["rows"]]
    lines += ["", f"{len(report['rows'])} edge(s). {report['basis'][0].upper()}{report['basis'][1:]}; "
                  f"'{NOT_STATED}' means no protocol or port was recognised in the label; the Label column shows what was "
                  "written."]
    lines += [f"note: {note}" for note in report["notes"]]
    lines.append(f"render: {report['render']}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("file", nargs="?", metavar="FILE")
    parser.add_argument("--mode", metavar="MODE")
    parser.add_argument("--baseline", metavar="ORIGINAL")
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--select-mode", action="store_true")
    parser.add_argument("--requested", metavar="MODE")
    parser.add_argument("--audience", metavar="TEXT")
    parser.add_argument("--matrix", action="store_true")
    parser.add_argument("--page", metavar="KEY")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--checker", metavar="PATH", default=str(DEFAULT_CHECKER))
    args = parser.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):  # a label may hold a character the console's encoding lacks
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    if args.select_mode and args.matrix:
        parser.error("use one of --select-mode and --matrix")
    if not args.select_mode and not args.file:
        parser.error("give a .drawio file")
    action = "--select-mode" if args.select_mode else "--matrix" if args.matrix else "a check"
    allowed = {"--select-mode": ("requested", "audience"), "--matrix": ("page",), "a check": ("mode", "baseline", "strict")}
    for option in ("mode", "baseline", "strict", "requested", "audience", "page"):
        if getattr(args, option) not in (None, False) and option not in allowed[action]:
            parser.error(f"--{option} does not apply to {action}")
    try:
        if args.select_mode and not args.file:
            report = select_mode(None, args.requested, args.audience)
            print(json.dumps(report, indent=2) if args.json else render_selection(report))
            return 0
        checker = load_checker(Path(args.checker))
        index, note = load_index(checker, Path(args.checker))
        if args.select_mode:
            _requested(args.requested)  # an invalid request is refused before the file is read
            report = select_mode(read_document(Path(args.file), checker, index), args.requested, args.audience)
            print(json.dumps(report, indent=2) if args.json else render_selection(report))
            return 0
        if args.matrix:
            report = run_matrix(Path(args.file), checker, index, args.page)
            print(json.dumps(report, indent=2) if args.json else render_matrix(report))
            return 0
        _requested(args.mode)
        report = run_check(Path(args.file), checker, index, args.mode, Path(args.baseline) if args.baseline else None,
                           args.strict, note)
    except NotRun as exc:
        if args.json:
            print(json.dumps({"result": NOT_RUN, "reasons": exc.reasons, "render": RENDER}, indent=2))
        else:
            print("\n".join([f"not run: {reason}" for reason in exc.reasons] + [f"render: {RENDER}", f"result: {NOT_RUN}"]))
        return 2
    print(json.dumps(report, indent=2) if args.json else render_check(report))
    return 0 if report["result"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
