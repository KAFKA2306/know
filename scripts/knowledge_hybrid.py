#!/usr/bin/env python3
"""Validate and query Know's append-only temporal knowledge ledger."""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date, datetime, time, timezone
from pathlib import Path
from typing import Any

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA_PATH = ROOT / "data" / "knowledge_events.jsonl"
SCHEMA_PATH = ROOT / "ontology" / "knowledge-event.schema.json"
SCHEMA = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
VALIDATOR = jsonschema.Draft202012Validator(
    SCHEMA, format_checker=jsonschema.FormatChecker()
)
TOKEN_RE = re.compile(r"\S+")


def load_events(path: Path = DEFAULT_DATA_PATH) -> list[dict[str, Any]]:
    """Read one JSON object per non-empty line; malformed input is an error."""
    events: list[dict[str, Any]] = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            value = json.loads(line)
        except json.JSONDecodeError as error:
            raise ValueError(f"line {line_number}: invalid JSON: {error.msg}") from error
        if not isinstance(value, dict):
            raise ValueError(f"line {line_number}: event must be a JSON object")
        events.append(value)
    return events


def parse_temporal(value: str) -> datetime:
    """Parse an ISO date or an offset-aware ISO timestamp into UTC."""
    try:
        parsed_date = date.fromisoformat(value)
    except ValueError:
        parsed_date = None
    if parsed_date is not None and value == parsed_date.isoformat():
        return datetime.combine(parsed_date, time.min, tzinfo=timezone.utc)
    parsed_datetime = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed_datetime.tzinfo is None or parsed_datetime.utcoffset() is None:
        raise ValueError("timestamp must include a UTC offset")
    return parsed_datetime.astimezone(timezone.utc)


def parse_as_of(value: str | None) -> datetime:
    if value is None:
        return datetime.combine(date.today(), time.min, tzinfo=timezone.utc)
    try:
        return parse_temporal(value)
    except ValueError as error:
        raise ValueError(f"invalid --as-of value {value!r}: {error}") from error


def validate_events(events: list[dict[str, Any]]) -> list[str]:
    """Return all structural, temporal, provenance, and graph errors."""
    errors: list[str] = []
    ids: dict[str, int] = {}
    for index, event in enumerate(events, 1):
        label = f"event[{index}]"
        for error in sorted(VALIDATOR.iter_errors(event), key=lambda item: list(map(str, item.path))):
            field = ".".join(str(part) for part in error.absolute_path) or "<root>"
            errors.append(f"{label}.{field}: {error.message}")
        event_id = event.get("id")
        if isinstance(event_id, str):
            if event_id in ids:
                errors.append(f"{label}.id: duplicate id {event_id!r} (event[{ids[event_id]}])")
            else:
                ids[event_id] = index
        verification_status = event.get("verification_status")
        verified_at = event.get("verified_at")
        for field in ("valid_from", "valid_until", "recorded_at", "verified_at"):
            temporal_value = event.get(field)
            if temporal_value is None:
                continue
            if not isinstance(temporal_value, str):
                continue  # JSON Schema reports the wrong type.
            try:
                parse_temporal(temporal_value)
                if field in {"recorded_at", "verified_at"} and "T" not in temporal_value.upper():
                    raise ValueError("timestamp must include a time component")
            except ValueError as error:
                errors.append(f"{label}.{field}: invalid ISO-8601 value ({error})")
        if verification_status == "verified" and verified_at is None:
            errors.append(f"{label}.verified_at: verified claims require a verification timestamp")
        if verification_status == "unverified" and verified_at is not None:
            errors.append(f"{label}.verified_at: unverified claims must use null")
        start = event.get("valid_from")
        end = event.get("valid_until")
        if isinstance(start, str) and isinstance(end, str):
            try:
                if parse_temporal(end) < parse_temporal(start):
                    errors.append(f"{label}.valid_until: must not precede valid_from")
            except ValueError:
                # The schema reports malformed dates/timestamps above.
                pass

    for index, event in enumerate(events, 1):
        predecessors = event.get("supersedes")
        if not isinstance(predecessors, list):
            continue
        for predecessor in predecessors:
            if isinstance(predecessor, str) and predecessor not in ids:
                errors.append(f"event[{index}].supersedes: dangling id {predecessor!r}")

    graph = {
        event.get("id"): [
            item
            for item in event.get("supersedes", [])
            if isinstance(item, str) and item in ids
        ]
        for event in events
        if isinstance(event.get("id"), str) and isinstance(event.get("supersedes"), list)
    }
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(node: str, trail: list[str]) -> None:
        if node in visiting:
            cycle_start = trail.index(node) if node in trail else 0
            cycle = " -> ".join([*trail[cycle_start:], node])
            errors.append(f"supersedes cycle: {cycle}")
            return
        if node in visited:
            return
        visiting.add(node)
        for predecessor in graph.get(node, []):
            visit(predecessor, [*trail, node])
        visiting.remove(node)
        visited.add(node)

    for node in graph:
        visit(node, [])
    return errors


def _as_of_datetime(value: date | datetime | str | None) -> datetime:
    if value is None:
        return parse_as_of(None)
    if isinstance(value, datetime):
        if value.tzinfo is None or value.utcoffset() is None:
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)
    if isinstance(value, date):
        return datetime.combine(value, time.min, tzinfo=timezone.utc)
    return parse_as_of(value)


def query_events(
    events: list[dict[str, Any]],
    *,
    q: str | None = None,
    subject: str | None = None,
    as_of: date | datetime | str | None = None,
    include_history: bool = False,
) -> list[dict[str, Any]]:
    """Return deterministic exact event fields for the requested temporal view."""
    if not q and not subject:
        raise ValueError("provide --q or --subject")
    cutoff = _as_of_datetime(as_of)
    superseded_ids = {
        predecessor
        for event in events
        if isinstance(event.get("valid_from"), str)
        and parse_temporal(event["valid_from"]) <= cutoff
        for predecessor in event.get("supersedes", [])
        if isinstance(predecessor, str)
    }
    terms = [token.casefold() for token in TOKEN_RE.findall(q or "")]
    results: list[dict[str, Any]] = []
    for event in events:
        try:
            start = parse_temporal(event["valid_from"])
            end_value = event["valid_until"]
            end = parse_temporal(end_value) if end_value is not None else None
        except (KeyError, TypeError, ValueError):
            continue
        if start > cutoff:
            continue
        if not include_history:
            if event.get("status") != "active" or event.get("id") in superseded_ids:
                continue
            if end is not None and end < cutoff:
                continue
        if subject and not str(event.get("subject", "")).startswith(subject):
            continue
        searchable = " ".join(
            [
                str(event.get("id", "")),
                str(event.get("subject", "")),
                str(event.get("claim", "")),
                json.dumps(event.get("source", ""), ensure_ascii=False),
            ]
        ).casefold()
        if any(term not in searchable for term in terms):
            continue
        results.append(
            {
                key: event[key]
                for key in (
                    "id",
                    "subject",
                    "claim",
                    "status",
                    "verification_status",
                    "valid_from",
                    "valid_until",
                    "source",
                    "verified_at",
                )
            }
        )
    results.sort(
        key=lambda item: (
            item["subject"],
            parse_temporal(item["valid_from"]),
            item["id"],
        )
    )
    return results


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    validate_parser = subparsers.add_parser("validate", help="validate the event ledger")
    validate_parser.add_argument("--data", type=Path, default=DEFAULT_DATA_PATH)
    query_parser = subparsers.add_parser("query", help="query current claims without an LLM")
    query_parser.add_argument("--data", type=Path, default=DEFAULT_DATA_PATH)
    query_parser.add_argument("--q", help="all whitespace-separated terms must match")
    query_parser.add_argument("--subject", help="canonical subject prefix")
    query_parser.add_argument("--as-of", dest="as_of")
    query_parser.add_argument("--include-history", action="store_true")
    query_parser.add_argument("--json", action="store_true", help="emit JSON records")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    try:
        events = load_events(args.data)
    except (OSError, UnicodeError, ValueError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    errors = validate_events(events)
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        print(f"FAIL: {len(errors)} event ledger errors", file=sys.stderr)
        return 1
    if args.command == "validate":
        print(f"PASS: {len(events)} temporal knowledge events are valid")
        return 0
    try:
        as_of = parse_as_of(args.as_of)
        results = query_events(
            events,
            q=args.q,
            subject=args.subject,
            as_of=as_of,
            include_history=args.include_history,
        )
    except ValueError as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for item in results:
            print(f"[{item['verification_status']}] {item['subject']} ({item['id']})")
            print(f"Claim: {item['claim']}")
            print(f"Valid: {item['valid_from']} → {item['valid_until'] or 'open'}")
            print(f"Source: {json.dumps(item['source'], ensure_ascii=False)}")
            print(f"Verified at: {item['verified_at'] or 'unverified'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
