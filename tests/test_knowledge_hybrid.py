from __future__ import annotations

import json
import subprocess
import sys
import time
from datetime import date
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import knowledge_hybrid as hybrid  # noqa: E402


def event(
    event_id: str,
    *,
    subject: str = "test/topic",
    claim: str = "A verified test claim.",
    status: str = "active",
    valid_from: str = "2026-01-01",
    valid_until: str | None = None,
    supersedes: list[str] | None = None,
    source: list[str] | str | None = None,
    recorded_at: str = "2026-01-01T00:00:00+00:00",
    verified_at: str | None = "2026-01-01T00:00:00+00:00",
    verification_status: str = "verified",
) -> dict:
    return {
        "id": event_id,
        "subject": subject,
        "claim": claim,
        "status": status,
        "valid_from": valid_from,
        "valid_until": valid_until,
        "supersedes": supersedes or [],
        "source": source if source is not None else ["know:test-fixture"],
        "recorded_at": recorded_at,
        "verified_at": verified_at,
        "verification_status": verification_status,
    }


def write_events(path: Path, events: list[dict]) -> None:
    path.write_text("".join(json.dumps(item) + "\n" for item in events), encoding="utf-8")


def test_superseded_event_is_excluded_by_default_and_available_as_history() -> None:
    events = [
        event("old", claim="Old cadence", status="superseded"),
        event("new", claim="Current cadence", supersedes=["old"]),
    ]

    current = hybrid.query_events(events, q="cadence", as_of=date(2026, 2, 1))
    history = hybrid.query_events(
        events, q="cadence", as_of=date(2026, 2, 1), include_history=True
    )

    assert [item["id"] for item in current] == ["new"]
    assert {item["id"] for item in history} == {"old", "new"}


def test_expired_and_not_yet_valid_events_are_excluded_deterministically() -> None:
    events = [
        event("expired", valid_until="2026-01-31"),
        event("future", valid_from="2026-03-01"),
        event("current"),
    ]

    result = hybrid.query_events(
        events, subject="test/topic", as_of=date(2026, 2, 1)
    )

    assert [item["id"] for item in result] == ["current"]


def test_future_superseding_event_does_not_change_an_earlier_as_of_view() -> None:
    events = [
        event("old", claim="Current through February", valid_from="2026-01-01"),
        event(
            "new",
            claim="Replacement begins in March",
            valid_from="2026-03-01",
            supersedes=["old"],
        ),
    ]

    result = hybrid.query_events(
        events, q="Current", as_of=date(2026, 2, 1)
    )

    assert [item["id"] for item in result] == ["old"]


@pytest.mark.parametrize(
    ("mutate", "message"),
    [
        (lambda item: item.pop("source"), "source"),
        (lambda item: item.update(recorded_at="not-a-timestamp"), "recorded_at"),
        (lambda item: item.update(valid_from="2026-02-01", valid_until="2026-01-31"), "valid_until"),
        (
            lambda item: item.update(verification_status="verified", verified_at=None),
            "verified_at",
        ),
    ],
)
def test_validator_fails_closed_on_malformed_events(mutate, message: str) -> None:
    invalid = event("bad")
    mutate(invalid)

    errors = hybrid.validate_events([invalid])

    assert errors
    assert any(message in error for error in errors)


def test_validator_rejects_duplicate_ids_dangling_and_cyclic_supersedes() -> None:
    duplicate = event("same")
    duplicate_again = event("same")
    errors = hybrid.validate_events([duplicate, duplicate_again])
    assert any("duplicate id" in error for error in errors)

    dangling = hybrid.validate_events([event("dangling", supersedes=["missing"])])
    assert any("missing" in error for error in dangling)

    cycle = hybrid.validate_events(
        [event("a", supersedes=["b"]), event("b", supersedes=["a"])]
    )
    assert any("cycle" in error for error in cycle)


def test_real_seed_answers_all_six_benchmark_cases_with_current_records() -> None:
    events = hybrid.load_events(hybrid.DEFAULT_DATA_PATH)
    assert hybrid.validate_events(events) == []
    cases = [
        ("--q", "Byosan daily 07:00"),
        ("--q", "Shorts visibility public private"),
        ("--q", "Pi 1.7.0"),
        ("--subject", "2511youtuber/discord"),
        ("--subject", "infra/local-llm/vram"),
        ("--subject", "knowledge/schema/corrections"),
    ]
    observed: list[list[dict]] = []
    started = time.perf_counter()
    for flag, value in cases:
        args = {"q": value} if flag == "--q" else {"subject": value}
        result = hybrid.query_events(events, as_of=date(2026, 12, 2), **args)
        assert result, f"no current event returned for {flag} {value}"
        observed.append(result)
    elapsed = time.perf_counter() - started

    assert elapsed < 1.0
    assert observed == [
        hybrid.query_events(
            events,
            as_of=date(2026, 12, 2),
            **({"q": value} if flag == "--q" else {"subject": value}),
        )
        for flag, value in cases
    ]
    assert all(
        {"claim", "valid_from", "valid_until", "source", "verified_at"} <= item.keys()
        for case in observed
        for item in case
    )
    superseded_ids = {
        predecessor
        for item in events
        for predecessor in item["supersedes"]
    }
    assert all(
        item["status"] == "active"
        and item["id"] not in superseded_ids
        and date.fromisoformat(item["valid_from"][:10]) <= date(2026, 12, 2)
        for case in observed
        for item in case
    )


def test_cli_query_emits_json_and_history_flag(tmp_path: Path) -> None:
    path = tmp_path / "events.jsonl"
    write_events(
        path,
        [
            event("old", claim="cadence old", status="superseded"),
            event("new", claim="cadence new", supersedes=["old"]),
        ],
    )
    script = ROOT / "scripts" / "knowledge_hybrid.py"
    base = [sys.executable, str(script), "query", "--data", str(path), "--q", "cadence", "--as-of", "2026-02-01", "--json"]

    current = subprocess.run(base, check=True, capture_output=True, text=True)
    history = subprocess.run(base + ["--include-history"], check=True, capture_output=True, text=True)

    assert [item["id"] for item in json.loads(current.stdout)] == ["new"]
    assert {item["id"] for item in json.loads(history.stdout)} == {"old", "new"}


def test_main_validate_and_query_modes_and_fail_closed_paths(tmp_path: Path, capsys) -> None:
    path = tmp_path / "events.jsonl"
    write_events(path, [event("one", claim="Current deterministic answer")])

    assert hybrid.main(["validate", "--data", str(path)]) == 0
    assert "PASS:" in capsys.readouterr().out

    assert hybrid.main(
        ["query", "--data", str(path), "--q", "deterministic", "--as-of", "2026-02-01", "--json"]
    ) == 0
    assert json.loads(capsys.readouterr().out)[0]["id"] == "one"

    assert hybrid.main(
        ["query", "--data", str(path), "--subject", "test/", "--as-of", "2026-02-01"]
    ) == 0
    assert "Current deterministic answer" in capsys.readouterr().out

    assert hybrid.main(["query", "--data", str(path), "--as-of", "bad-date", "--q", "x"]) == 2
    assert "invalid --as-of" in capsys.readouterr().err
    assert hybrid.main(["query", "--data", str(path)]) == 2
    assert "provide --q or --subject" in capsys.readouterr().err

    missing_path = tmp_path / "missing.jsonl"
    assert hybrid.main(["validate", "--data", str(missing_path)]) == 1
    assert "FAIL:" in capsys.readouterr().err

    malformed_path = tmp_path / "malformed.jsonl"
    malformed_path.write_text("not-json\n", encoding="utf-8")
    assert hybrid.main(["validate", "--data", str(malformed_path)]) == 1
    assert "line 1" in capsys.readouterr().err

    non_object_path = tmp_path / "non-object.jsonl"
    non_object_path.write_text("[]\n", encoding="utf-8")
    assert hybrid.main(["validate", "--data", str(non_object_path)]) == 1
    assert "JSON object" in capsys.readouterr().err

    invalid_path = tmp_path / "invalid.jsonl"
    invalid = event("invalid")
    invalid.pop("source")
    write_events(invalid_path, [invalid])
    assert hybrid.main(["validate", "--data", str(invalid_path)]) == 1
    assert "source" in capsys.readouterr().err


def test_temporal_parser_handles_dates_offsets_and_naive_values() -> None:
    assert hybrid.parse_temporal("2026-02-01T03:00:00+03:00").isoformat() == "2026-02-01T00:00:00+00:00"
    assert hybrid.parse_temporal("2026-02-01T00:00:00Z").isoformat() == "2026-02-01T00:00:00+00:00"
    assert hybrid.parse_temporal("2026-02-01").isoformat() == "2026-02-01T00:00:00+00:00"
    with pytest.raises(ValueError, match="UTC offset"):
        hybrid.parse_temporal("2026-02-01T00:00:00")
    with pytest.raises(ValueError, match="invalid --as-of"):
        hybrid.parse_as_of("2026-02-30")
    assert hybrid.parse_as_of(None).tzinfo is not None
    assert hybrid._as_of_datetime(date(2026, 2, 1)).isoformat() == "2026-02-01T00:00:00+00:00"
    assert hybrid._as_of_datetime(hybrid.datetime(2026, 2, 1)).isoformat() == "2026-02-01T00:00:00+00:00"
    assert hybrid._as_of_datetime(hybrid.datetime(2026, 2, 1, tzinfo=hybrid.timezone.utc)).isoformat() == "2026-02-01T00:00:00+00:00"
