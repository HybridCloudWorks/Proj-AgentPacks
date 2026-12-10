#!/usr/bin/env python3
"""Validate a rules-of-engagement JSON file and answer whether a target is in scope at a given time.

It checks a document. It never resolves names, sends traffic or touches a system, and it is not an enforcement
boundary: the signed rules of engagement, the identity in use and the host's permission settings are the real limits.

  python scope_guard.py validate roe.json
  python scope_guard.py check roe.json --target 192.0.2.10 --at 2026-12-14T09:30:00-06:00 --technique port-scan

Decision rules for `check`: an invalid file puts everything out of scope; a file whose status is not "signed"
puts everything out of scope; exclusions win over inclusions; a target that cannot be parsed is out of scope; a
time outside the window, or a time that cannot be placed in the window's time zone, is out of scope; a technique
that is prohibited or not listed as permitted is out of scope. Exclusions are matched more widely than targets:
a URL exclusion applies to its host and path under any scheme, port, letter case or spelling of the path, a
hostname exclusion also excludes its subdomains, and an excluded "*.name" also excludes "name". A hostname,
address or network that a URL exclusion covers in part is out of scope: check a full URL instead. IPv4-mapped
IPv6 forms ("::ffff:192.0.2.1") are rejected in the file and as targets: write the IPv4 form.

Exit 0 when the file is valid or the target is in scope, 1 when the file is invalid or the target is out of scope,
2 for a usage error or unreadable input.
"""
from __future__ import annotations

import argparse
import ipaddress
import json
import re
import sys
import uuid
from datetime import date, datetime, timedelta, timezone
from urllib.parse import unquote, urlsplit

EXIT_OK, EXIT_FAIL, EXIT_USAGE = 0, 1, 2
MAX_BYTES = 2 * 1024 * 1024
TARGET_KEYS = ("cidrs", "hostnames", "urls", "cloud_accounts")
# The top-level keys the field reference documents. Any other key is reported as a warning and is not read.
TOP_LEVEL_KEYS = ("engagement_id", "engagement_type", "status", "version", "authorization_reference", "authorizer",
                  "targets", "exclusions", "window", "permitted_techniques", "prohibited_techniques", "data_handling",
                  "emergency_contacts", "stop_conditions", "provider_policy_confirmation")
# Technique classes that no rules of engagement can permit.
NEVER_PERMITTED = {"denial-of-service", "destructive-action", "malware-deployment", "self-propagating-code",
                   "third-party-testing", "provider-infrastructure-testing"}
# Technique classes that are valid only when engagement_type is "red-team".
RED_TEAM_ONLY = {"detection-evasion", "persistence"}
TECHNIQUE_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
LABEL_RE = re.compile(r"^(?!-)[a-z0-9_-]{1,63}(?<!-)$")
OFFSET_RE = re.compile(r"^(?:UTC)?([+-])(\d{2}):?(\d{2})$")
DEFAULT_PORTS = {"http": 80, "https": 443}
# A percent-encoded "/" or "\\". Servers disagree on whether it separates segments, so a path that holds one is rejected.
ENCODED_SEPARATOR_RE = re.compile(r"%(?:2f|5c)", re.IGNORECASE)
PLACEHOLDER_RE = re.compile(r"^(tbd|todo|n/?a|none|unknown|\?+|-+)$", re.IGNORECASE)
STATUSES = ("draft", "signed")
# A listed network broader than this is an error: no single authorizer controls that much address space.
BROADEST_PREFIX = {4: 8, 6: 16}
# IPv4-mapped IPv6 space. Entries and targets inside it are rejected, so one address has one spelling.
IPV4_MAPPED = ipaddress.ip_network("::ffff:0:0/96")
MAX_ECHO = 200


def _printable(value: object, limit: int | None = None) -> str:
    """Return text that is safe to echo on one output line: control and other non-printing characters are
    escaped, so a caller or file value cannot start a line of its own, and long text is cut at `limit`."""
    text = "".join(ch if ch.isprintable() else ch.encode("unicode_escape").decode("ascii") for ch in str(value))
    return text if limit is None or len(text) <= limit else text[:limit] + "..."


def _text(value: object) -> str:
    return value.strip() if isinstance(value, str) else ""


def _filled(value: object) -> bool:
    text = _text(value)
    return bool(text) and not PLACEHOLDER_RE.match(text)


def _host(value: str) -> str | None:
    """Return a normalised DNS name (lower case, no trailing dot), or None. A leading "*." is kept."""
    name = value.strip().lower().rstrip(".")
    body = name[2:] if name.startswith("*.") else name
    if not body or len(body) > 253 or "." not in body:
        return None
    labels = body.split(".")
    if not all(LABEL_RE.match(label) for label in labels) or labels[-1].isdigit():
        return None
    return name


def _network(value: str) -> ipaddress.IPv4Network | ipaddress.IPv6Network | None:
    """Parse an address or network. IPv4-mapped IPv6 forms and scoped addresses are rejected (None)."""
    try:
        network = ipaddress.ip_network(value.strip(), strict=False)
    except ValueError:
        return None
    if "%" in value or (network.version == 6 and network.subnet_of(IPV4_MAPPED)):
        return None
    return network


def _path(raw: str) -> str | None:
    """Return the path in one comparable form, or None when it stays ambiguous.

    The path is percent-decoded once, empty and "." segments are dropped and ".." segments are resolved, so that
    two spellings of the same resource compare equal and an excluded path cannot be reached under another
    spelling. A path that still holds "%", a backslash or a control character after decoding is rejected, and so
    is a decoded path that holds "?" or "#" or a segment that ends in a space or a dot. A path whose raw form holds
    an encoded "/" or "\\" is rejected, and so is a segment that is "." or ".." only once its ";" path parameters
    are removed ("..;x"): inclusion is decided on one spelling, and a server may route either on another one.
    """
    if ENCODED_SEPARATOR_RE.search(raw):
        return None
    text = unquote(raw or "/", errors="strict") if "%" in raw else (raw or "/")
    if "%" in text or "\\" in text or any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in text):
        return None
    if "?" in text or "#" in text:  # only an encoded "?" or "#" reaches here; servers disagree on what it means
        return None
    kept: list[str] = []
    for segment in text.split("/"):
        if segment in ("", "."):
            continue
        # A trailing space or dot is dropped by some servers and file systems, so "admin." may be "admin".
        if any(part not in ("", ".", "..") and part.endswith((" ", ".")) for part in (segment, segment.split(";", 1)[0])):
            return None
        if segment not in (".", "..") and segment.split(";", 1)[0] in (".", ".."):
            return None  # "..;x" climbs on a server that drops path parameters and is a plain name on one that keeps them
        if segment == "..":
            if kept:
                kept.pop()
            continue
        kept.append(segment)
    return "/" + "/".join(kept)


def _exclusion_paths(path: str) -> set[str]:
    """Return the spellings of a normalised path that an exclusion is compared under.

    Exclusions compare without regard to letter case. A segment may carry ";" path parameters, which some servers
    drop before routing, so the path is also compared with the parameters removed and the dot segments resolved
    again. A URL is excluded when any spelling is at or below an excluded path.
    """
    lowered = path.lower()
    stripped = _path("/".join(segment.split(";", 1)[0] for segment in lowered.split("/")))
    return {lowered, stripped or lowered}


def _url(value: str) -> tuple[str, str, int, str] | None:
    """Return (scheme, host, port, path) for an http or https URL, or None.

    A host that is an IP address is returned in its canonical form, so two spellings of one address compare equal.
    A host that holds "*" is rejected: a wildcard is a hostname entry, never part of a URL."""
    try:
        parts = urlsplit(value.strip())
        port = parts.port
    except ValueError:
        return None
    scheme = parts.scheme.lower()
    if scheme not in DEFAULT_PORTS or not parts.hostname or parts.username or parts.password:
        return None
    host = parts.hostname.lower().rstrip(".")
    if "*" in host:
        return None
    try:
        ipaddress.ip_address(host)
    except ValueError:
        if _host(host) is None:
            return None
    else:
        address = _network(host)
        if address is None:  # IPv4-mapped IPv6
            return None
        host = str(address.network_address)
    try:
        path = _path(parts.path)
    except ValueError:  # percent-encoded bytes that are not UTF-8
        return None
    if path is None or port == 0:  # port 0 is not a port a client can reach, and it is not the default port
        return None
    return scheme, host, DEFAULT_PORTS[scheme] if port is None else port, path


def _account_id(value: object) -> str | None:
    """Normalise a cloud account, subscription or project identifier, or return None."""
    text = _text(value).lower()
    if re.fullmatch(r"\d{12}", text):
        return text
    try:
        return str(uuid.UUID(text)) if len(text) == 36 else _project(text)
    except ValueError:
        return _project(text)


def _project(text: str) -> str | None:
    return text if re.fullmatch(r"[a-z][a-z0-9-]{4,28}[a-z0-9]", text) else None


def _zone(name: str) -> timezone | object | None:
    """Resolve a time zone label: "UTC", a fixed offset such as "-06:00", or an IANA name when the host has zone data."""
    label = name.strip()
    if label.upper() in {"UTC", "Z"}:
        return timezone.utc
    match = OFFSET_RE.match(label)
    if match:
        if int(match.group(2)) > 23 or int(match.group(3)) > 59:
            return None  # load_rules reports an offset out of range as an error
        delta = timedelta(hours=int(match.group(2)), minutes=int(match.group(3)))
        return timezone(delta if match.group(1) == "+" else -delta)
    try:
        from zoneinfo import ZoneInfo
        return ZoneInfo(label)
    except Exception:  # missing zone database or unknown name: the caller fails closed
        return None


def _moment(value: object, zone: object | None) -> datetime | None:
    """Parse an ISO 8601 time. A time without an offset is placed in `zone`; with no usable zone it is rejected."""
    text = _text(value)
    if not text:
        return None
    try:
        parsed = datetime.fromisoformat(text[:-1] + "+00:00" if text.endswith(("Z", "z")) else text)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        if zone is None:
            return None
        parsed = parsed.replace(tzinfo=zone)
    try:
        return parsed.astimezone(timezone.utc)
    except (OverflowError, ValueError):  # a time at the edge of the calendar has no UTC form
        return None


def _target_set(block: object, where: str, errors: list[str]) -> dict[str, list]:
    """Parse a targets or exclusions block into typed lists, recording every entry that does not parse."""
    parsed: dict[str, list] = {key: [] for key in TARGET_KEYS}
    if not isinstance(block, dict):
        errors.append(f"{where}: must be an object with the keys {', '.join(TARGET_KEYS)}")
        return parsed
    for key in sorted(set(block) - set(TARGET_KEYS)):
        errors.append(f"{where}.{_printable(key, MAX_ECHO)}: unknown key; the keys are {', '.join(TARGET_KEYS)}")
    for key in TARGET_KEYS:
        items = block.get(key)
        if not isinstance(items, list):
            errors.append(f"{where}.{key}: must be a list (use [] when there are none)")
            continue
        for index, item in enumerate(items):
            spot = f"{where}.{key}[{index}]"
            if key == "cloud_accounts":
                ident = _account_id(item.get("id")) if isinstance(item, dict) else None
                provider = _text(item.get("provider")).lower() if isinstance(item, dict) else ""
                if ident is None or not provider:
                    errors.append(f"{spot}: needs a provider and a valid account, subscription or project id")
                else:
                    parsed[key].append((provider, ident))
                continue
            value = {"cidrs": _network, "hostnames": _host, "urls": _url}[key](item) if isinstance(item, str) else None
            if value is None:
                errors.append(f"{spot}: cannot be parsed as an entry of {key}")
            elif where == "targets" and key == "cidrs" and ipaddress.ip_interface(item.strip()).ip != value.network_address:
                errors.append(f"{spot}: host bits are set; write the network address ({value}) or one address "
                              "without a prefix")
            else:
                parsed[key].append(value)
    return parsed


def _techniques(doc: dict, key: str, errors: list[str]) -> set[str]:
    items = doc.get(key)
    if not isinstance(items, list) or (key == "permitted_techniques" and not items):
        errors.append(f"{key}: must be a list" + (" with at least one class" if key.startswith("permitted") else ""))
        return set()
    result = set()
    for index, item in enumerate(items):
        name = _text(item).lower()
        if not TECHNIQUE_RE.match(name):
            errors.append(f"{key}[{index}]: technique classes are lower-case words joined by hyphens")
        else:
            result.add(name)
    return result


def _authorization_status(doc: dict, errors: list[str]) -> str:
    """Check the engagement id, status and authorizer. Returns the status text as written, in lower case."""
    if not _filled(doc.get("engagement_id")):
        errors.append("engagement_id: required")
    status = _text(doc.get("status")).lower()
    if status not in STATUSES:
        errors.append('status: required, "draft" until the authorizer signs and "signed" afterwards')
    authorizer = doc.get("authorizer") if isinstance(doc.get("authorizer"), dict) else {}
    for field in ("name", "role"):
        if not _filled(authorizer.get(field)):
            errors.append(f"authorizer.{field}: required (a named person with authority over every target)")
    if status == "draft":
        # The human fills in the reference to the signed authorization; a draft may leave it empty.
        if "statement_of_authority" in authorizer and not isinstance(authorizer["statement_of_authority"], str):
            errors.append("authorizer.statement_of_authority: must be text, or empty while the status is \"draft\"")
    elif not _filled(authorizer.get("statement_of_authority")):
        errors.append("authorizer.statement_of_authority: required (the reference to the signed authorization "
                      "and its date); only a file with status \"draft\" may leave it empty")
    return status


def _optional_fields(doc: dict, status: str, errors: list[str]) -> None:
    for field in ("authorization_reference", "version"):
        value = doc.get(field)
        if field == "version" and isinstance(value, int) and not isinstance(value, bool) and value >= 0:
            continue
        if field in doc and not (_filled(value) or (status == "draft" and value == "")):
            errors.append(f"{field}: optional, but when present it must not be empty or a placeholder")


def _breadth(networks: list, errors: list[str], warnings: list[str]) -> None:
    for network in networks:
        if network.prefixlen < BROADEST_PREFIX[network.version]:
            errors.append(f"targets.cidrs: {network} is broader than /{BROADEST_PREFIX[network.version]}; "
                          "list the networks the authorizer controls")
        elif network.prefixlen < (16 if network.version == 4 else 48):
            warnings.append(f"targets.cidrs: {network} is very broad; confirm the authorizer controls all of it")


def _wholly_excluded(rules: dict, warnings: list[str]) -> None:
    for kind, key in (("cidr", "cidrs"), ("hostname", "hostnames"), ("url", "urls"), ("account", "cloud_accounts")):
        for value in rules["targets"][key]:
            covered = _covers(kind, value[1] if kind == "account" else value, rules["exclusions"],
                              exclusion=kind != "cidr")
            if covered:
                warnings.append(f"targets.{key}: {_show(kind, value)} is wholly covered by an exclusion ({covered}), "
                                "so it can never be in scope")


def _targets_and_exclusions(doc: dict, rules: dict, errors: list[str], warnings: list[str]) -> None:
    rules["targets"] = _target_set(doc.get("targets"), "targets", errors)
    if "exclusions" not in doc:
        errors.append("exclusions: required, even when every list in it is empty")
        rules["exclusions"] = {key: [] for key in TARGET_KEYS}
    else:
        rules["exclusions"] = _target_set(doc.get("exclusions"), "exclusions", errors)
    if not any(rules["targets"].values()):
        errors.append("targets: at least one target is required")
    _breadth(rules["targets"]["cidrs"], errors, warnings)
    _wholly_excluded(rules, warnings)


def _window(doc: dict, rules: dict, errors: list[str], warnings: list[str]) -> None:
    window = doc.get("window") if isinstance(doc.get("window"), dict) else {}
    zone_name = _text(window.get("timezone"))
    zone = _zone(zone_name) if zone_name else None
    if not zone_name:
        errors.append("window.timezone: required (UTC, a fixed offset such as -06:00, or an IANA name)")
    elif zone is None and OFFSET_RE.match(zone_name):
        errors.append("window.timezone: offset is out of range (hours 00 to 23, minutes 00 to 59)")
    elif zone is None:
        warnings.append(f"window.timezone: '{zone_name}' cannot be resolved on this host; times need explicit offsets")
    start, end = _moment(window.get("start"), zone), _moment(window.get("end"), zone)
    if start is None or end is None:
        errors.append("window.start and window.end: required ISO 8601 times that can be placed in the time zone")
    elif end <= start:
        errors.append("window: end must be later than start")
    rules["zone"], rules["start"], rules["end"] = zone, start, end


def _technique_rules(doc: dict, rules: dict, errors: list[str], warnings: list[str]) -> None:
    permitted = _techniques(doc, "permitted_techniques", errors)
    prohibited = _techniques(doc, "prohibited_techniques", errors)
    red_team = _text(doc.get("engagement_type")).lower() == "red-team"
    for name in sorted(permitted & NEVER_PERMITTED):
        errors.append(f"permitted_techniques: '{name}' can never be permitted")
    for name in sorted(permitted & RED_TEAM_ONLY):
        if not red_team:
            errors.append(f"permitted_techniques: '{name}' needs engagement_type \"red-team\"")
    for name in sorted(permitted & prohibited):
        warnings.append(f"'{name}' is both permitted and prohibited; it is treated as prohibited")
    rules["permitted"], rules["prohibited"] = permitted, prohibited | NEVER_PERMITTED


def _handling_and_contacts(doc: dict, errors: list[str]) -> None:
    handling = doc.get("data_handling") if isinstance(doc.get("data_handling"), dict) else {}
    for field in ("classification", "storage", "retention", "sensitive_data_rule"):
        if not _filled(handling.get(field)):
            errors.append(f"data_handling.{field}: required")
    contacts = doc.get("emergency_contacts")
    if not isinstance(contacts, list) or not contacts:
        errors.append("emergency_contacts: at least one contact is required")
    else:
        for index, contact in enumerate(contacts):
            if not isinstance(contact, dict) or not all(_filled(contact.get(f)) for f in ("name", "role", "channel")):
                errors.append(f"emergency_contacts[{index}]: needs name, role and channel")
    stops = doc.get("stop_conditions")
    if not isinstance(stops, list) or not stops or not all(_filled(item) for item in stops):
        errors.append("stop_conditions: at least one stop condition is required")


def _confirmed_provider(entry: object, spot: str, errors: list[str]) -> str | None:
    """Record what is wrong with one confirmation entry. Returns the provider only when the entry says its
    policy permits the activity; a "not-applicable" entry confirms no provider."""
    if not isinstance(entry, dict) or not _filled(entry.get("provider")):
        errors.append(f"{spot}: needs a provider")
        return None
    provider = _text(entry["provider"]).lower()
    if provider == "not-applicable":
        if not _filled(entry.get("reason")):
            errors.append(f"{spot}: 'not-applicable' needs a reason")
        return None
    if not _text(entry.get("policy_url")).lower().startswith("https://"):
        errors.append(f"{spot}: policy_url must be the provider's own https page")
    try:
        date.fromisoformat(_text(entry.get("checked_on")))
    except ValueError:
        errors.append(f"{spot}: checked_on must be the date the policy was read (YYYY-MM-DD)")
    if not _filled(entry.get("confirmed_by")):
        errors.append(f"{spot}: confirmed_by is required")
    if entry.get("permits_activity") is not True:
        errors.append(f"{spot}: permits_activity must be true; the policy does not allow the planned activity")
        return None
    return provider


def _provider_confirmations(doc: dict, rules: dict, errors: list[str]) -> None:
    confirmations = doc.get("provider_policy_confirmation")
    confirmed: set[str] = set()
    if not isinstance(confirmations, list) or not confirmations:
        errors.append("provider_policy_confirmation: at least one entry is required")
        confirmations = []
    for index, entry in enumerate(confirmations):
        provider = _confirmed_provider(entry, f"provider_policy_confirmation[{index}]", errors)
        if provider is not None:
            confirmed.add(provider)
    for provider, ident in rules["targets"]["cloud_accounts"]:
        if provider not in confirmed:
            errors.append(f"provider_policy_confirmation: no confirmed entry for provider '{provider}' ({ident})")


def load_rules(doc: object) -> tuple[dict, list[str], list[str]]:
    """Validate a rules-of-engagement document. Returns (parsed rules, errors, warnings)."""
    errors: list[str] = []
    warnings: list[str] = []
    if not isinstance(doc, dict):
        return {}, ["the file must hold one JSON object"], warnings
    rules: dict = {}
    for key in sorted(set(doc) - set(TOP_LEVEL_KEYS)):
        warnings.append(f"{_printable(key, MAX_ECHO)}: unknown key; scope_guard.py does not read it")

    # The sections run in a fixed order, so errors and warnings are reported in the order of the document.
    status = _authorization_status(doc, errors)
    rules["status"] = status if status in STATUSES else ""
    _optional_fields(doc, status, errors)
    _targets_and_exclusions(doc, rules, errors, warnings)
    _window(doc, rules, errors, warnings)
    _technique_rules(doc, rules, errors, warnings)
    _handling_and_contacts(doc, errors)
    _provider_confirmations(doc, rules, errors)
    return rules, errors, warnings


def _host_matches(host: str, patterns: list[str], exclusion: bool = False) -> bool:
    """A listed name covers itself and "*.name" covers its subdomains. An excluded name also covers its subdomains,
    and an excluded "*.name" also covers "name" itself."""
    for pattern in patterns:
        if host == pattern or (pattern.startswith("*.") and host.endswith(pattern[1:])):
            return True
        if exclusion and (host == pattern[2:] if pattern.startswith("*.") else host.endswith("." + pattern)):
            return True
    return False


def _at_or_below(path: str, entry: str) -> bool:
    return path == entry or path.startswith(entry if entry.endswith("/") else entry + "/")


def _url_matches(url: tuple[str, str, int, str], entries: list[tuple[str, str, int, str]],
                 exclusion: bool = False) -> bool:
    """A target URL needs the same scheme, host and port. An exclusion applies to its host and path whatever the
    scheme, port, letter case or path parameters, on the target and on the entry."""
    scheme, host, port, path = url
    for e_scheme, e_host, e_port, e_path in entries:
        if exclusion:
            if host == e_host and any(_at_or_below(spelling, entry) for spelling in _exclusion_paths(path)
                                      for entry in _exclusion_paths(e_path)):
                return True
        elif (scheme, host, port) == (e_scheme, e_host, e_port) and _at_or_below(path, e_path):
            return True
    return False


def _excluded_below(url: tuple[str, str, int, str], exclusions: dict[str, list]) -> list[str]:
    """Return the excluded URL paths that lie below a URL target, under any spelling an exclusion is compared in."""
    _scheme, host, _port, path = url
    return sorted({e_path for _e_scheme, e_host, _e_port, e_path in exclusions["urls"]
                   if e_host == host and any(_at_or_below(entry, spelling) for spelling in _exclusion_paths(path)
                                             for entry in _exclusion_paths(e_path))})


def _show(kind: str, value: object) -> str:
    if kind == "url":
        scheme, host, port, path = value
        return f"{scheme}://{host}:{port}{path}"
    return str(value[1] if kind == "account" else value)


def classify(raw: str) -> tuple[str, object] | None:
    """Work out what kind of target the caller gave. None means it cannot be parsed."""
    text = raw.strip()
    if not text or any(ch.isspace() for ch in text):
        return None
    if "://" in text:
        url = _url(text)
        return ("url", url) if url else None
    network = _network(text)
    if network is not None:
        return ("cidr", network)
    if "/" in text:
        return None
    host = _host(text)
    if host and not host.startswith("*."):
        return ("hostname", host)
    ident = _account_id(text)
    return ("account", ident) if ident else None


def _covers(kind: str, value: object, block: dict[str, list], exclusion: bool) -> str | None:
    """Return the reason `block` covers the target, or None. Exclusions match on any overlap."""
    if kind == "account":
        return f"cloud account {value}" if any(ident == value for _, ident in block["cloud_accounts"]) else None
    if kind == "hostname":
        return f"hostname {value}" if _host_matches(value, block["hostnames"], exclusion) else None
    if kind == "cidr":
        for network in block["cidrs"]:
            if network.version != value.version:
                continue
            if value.subnet_of(network) or (exclusion and value.overlaps(network)):
                return f"network {network}"
        return None
    host = value[1]
    address = _network(host)
    if _url_matches(value, block["urls"], exclusion):
        return "URL entry"
    if address is not None:
        return _covers("cidr", address, block, exclusion)
    return f"hostname {host}" if _host_matches(host, block["hostnames"], exclusion) else None


def _partly_excluded(kind: str, value: object, exclusions: dict[str, list]) -> bool:
    """True when a URL exclusion names part of the host or network the caller gave."""
    for _scheme, host, _port, _path in exclusions["urls"]:
        if kind == "hostname" and host == value:
            return True
        address = _network(host)
        if kind == "cidr" and address is not None and address.version == value.version and address.overlaps(value):
            return True
    return False


def _coverage_verdict(rules: dict, kind: str, value: object, reasons: list[str]) -> bool:
    """Record why the target is or is not covered. True only for a listed target that no exclusion touches."""
    covered = False
    excluded = _covers(kind, value, rules["exclusions"], exclusion=True)
    included = _covers(kind, value, rules["targets"], exclusion=False)
    if excluded:
        reasons.append(f"excluded by {excluded} (exclusions win over inclusions)")
    elif included:
        covered = True
        reasons.append(f"listed target: {included}")
        below = _excluded_below(value, rules["exclusions"]) if kind == "url" else []
        if below:
            reasons.append(f"note: excluded paths below this URL stay out of scope: {', '.join(below)}")
    else:
        reasons.append(f"{kind} is not covered by any listed target")
    if not excluded and _partly_excluded(kind, value, rules["exclusions"]):
        covered = False
        reasons.append(f"part of this {'hostname' if kind == 'hostname' else 'address or network'} is excluded by a "
                       "URL exclusion, so the whole of it cannot be in scope; check a full URL instead")
    return covered


def _resolution_notes(rules: dict, kind: str, value: object, reasons: list[str]) -> None:
    """Note the exclusions that are not applied because nothing here resolves names to addresses."""
    if kind in {"cidr", "account"} and (rules["exclusions"]["hostnames"] or rules["exclusions"]["urls"]):
        reasons.append("note: hostname and URL exclusions are not resolved to addresses; check them by hand")
    named = kind == "hostname" or (kind == "url" and _network(value[1]) is None)
    if named and rules["exclusions"]["cidrs"]:
        reasons.append("note: names are not resolved to addresses, so excluded networks are not applied to this "
                       "name; resolve it and check its addresses too")


def _time_verdict(rules: dict, at: str | None, reasons: list[str]) -> bool:
    """Record the time test. True only for a time that parses and lies inside the window."""
    moment = datetime.now(timezone.utc) if at is None else _moment(at, rules["zone"])
    if moment is None:
        reasons.append("time cannot be parsed or placed in the window's time zone; give an explicit UTC offset")
        return False
    if not rules["start"] <= moment <= rules["end"]:
        reasons.append(f"time {moment.isoformat()} is outside the window "
                       f"{rules['start'].isoformat()} to {rules['end'].isoformat()}")
        return False
    reasons.append(f"time {moment.isoformat()} is inside the window")
    return True


def _technique_verdict(rules: dict, technique: str | None, reasons: list[str]) -> bool:
    """Record the technique test. False for a prohibited or unlisted technique; no technique is not checked."""
    if technique is None:
        reasons.append("note: no --technique was given, so the technique was not checked")
        return True
    name = _printable(technique.strip().lower(), MAX_ECHO)
    if name in rules["prohibited"]:
        reasons.append(f"technique '{name}' is prohibited")
        return False
    if name not in rules["permitted"]:
        reasons.append(f"technique '{name}' is not listed as permitted")
        return False
    reasons.append(f"technique '{name}' is permitted")
    return True


def decide(rules: dict, target: str, at: str | None, technique: str | None) -> tuple[bool, list[str]]:
    """Return (in scope, reasons). Every failed test is reported, not only the first."""
    reasons: list[str] = []
    found = classify(target)
    if found is None:
        return False, ["target cannot be parsed as an IP address, network, hostname, URL or cloud account id"]
    kind, value = found
    signed = rules.get("status") == "signed"
    if not signed:
        reasons.append("the rules of engagement are not signed (status is not \"signed\"); a draft authorizes nothing")
    # Each test runs and records its reason before the verdicts are combined: no test is skipped by an earlier failure.
    covered = _coverage_verdict(rules, kind, value, reasons)
    _resolution_notes(rules, kind, value, reasons)
    timely = _time_verdict(rules, at, reasons)
    allowed = _technique_verdict(rules, technique, reasons)
    return signed and covered and timely and allowed, reasons


def _unique_keys(pairs: list[tuple[str, object]]) -> dict:
    """Build a JSON object, refusing a key that appears twice: the later value would silently replace the first."""
    result: dict = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key {_printable(key, MAX_ECHO)!r} in a JSON object")
        result[key] = value
    return result


def read_document(path: str) -> object:
    with open(path, "rb") as handle:
        data = handle.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("file is larger than 2 MiB")
    try:
        return json.loads(data.decode("utf-8-sig"), object_pairs_hook=_unique_keys)
    except RecursionError:
        raise ValueError("JSON is nested too deeply") from None


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="scope_guard.py",
        description="Validate a rules-of-engagement JSON file, or check whether a target is in scope at a given "
                    "time. Reads one local file; never resolves names or contacts a system. A file whose status "
                    "is \"draft\" can validate, but nothing is in scope until its status is \"signed\". Anything "
                    "ambiguous is out of scope.",
        epilog="Exit 0: valid or in scope. Exit 1: invalid or out of scope. Exit 2: usage error or unreadable input.")
    commands = parser.add_subparsers(dest="command", required=True)
    validate = commands.add_parser("validate", help="check that every required field is present and well formed")
    validate.add_argument("roe", help="path to the rules-of-engagement JSON file")
    check = commands.add_parser("check", help="answer whether one target is in scope")
    check.add_argument("roe", help="path to the rules-of-engagement JSON file")
    check.add_argument("--target", required=True, help="IP address, CIDR, hostname, http(s) URL or cloud account id")
    check.add_argument("--at", help="ISO 8601 time, ideally with a UTC offset (default: now)")
    check.add_argument("--technique", help="technique class to test against the permitted and prohibited lists; "
                                           "without it the technique is not checked and the output says so")
    return parser


def _safe_output() -> None:
    """Keep a character the console or pipe cannot encode from raising: it is written as a backslash escape."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")


def main(argv: list[str] | None = None) -> int:
    _safe_output()
    args = build_parser().parse_args(argv)
    try:
        document = read_document(args.roe)
    except (OSError, ValueError) as error:
        print(f"ERROR: cannot read {_printable(args.roe)}: {_printable(error)}", file=sys.stderr)
        return EXIT_USAGE
    if not isinstance(document, dict):
        print(f"ERROR: {_printable(args.roe)} must hold one JSON object", file=sys.stderr)
        return EXIT_USAGE
    rules, errors, warnings = load_rules(document)
    for warning in warnings:
        print(f"WARNING: {_printable(warning)}")
    for error in errors:
        print(f"INVALID: {_printable(error)}")
    if args.command == "validate":
        if rules.get("status") == "draft":
            print("NOTE: status is \"draft\": the authorization reference may be empty, and check answers "
                  "OUT OF SCOPE for every target until the authorizer signs and the status is \"signed\"")
        print(f"RESULT: {'INVALID' if errors else 'VALID'} ({len(errors)} errors, {len(warnings)} warnings)")
        return EXIT_FAIL if errors else EXIT_OK
    if errors:
        print("RESULT: OUT OF SCOPE (the rules of engagement are invalid, so nothing is in scope)")
        return EXIT_FAIL
    in_scope, reasons = decide(rules, args.target, args.at, args.technique)
    for reason in reasons:
        print(f"- {_printable(reason)}")
    draft = " (the rules of engagement are a draft, so nothing is in scope)" if rules.get("status") != "signed" else ""
    print(f"RESULT: {'IN SCOPE' if in_scope else 'OUT OF SCOPE'} for target {_printable(args.target.strip(), MAX_ECHO)}{draft}")
    return EXIT_OK if in_scope else EXIT_FAIL


if __name__ == "__main__":
    sys.exit(main())
