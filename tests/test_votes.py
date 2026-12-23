import base64
import gzip
import json
from pathlib import Path

import pytest

from qualms.votes import clean, decode, save

SITE = Path(__file__).parent.parent / "site"


def _vote(**changes):
    run = json.loads((SITE / "data/2026-12-23-muse-pilot.json").read_text())
    a, b = (next(s for s in run["samples"] if s["task"] == "voxel_castle" and s["model"] == m) for m in ("GSQ-IQ3_XXS", "GSQ-IQ2_S"))
    return {"run": run["id"], "task": "x", "a": a["id"], "b": b["id"], "a_model": "x", "b_model": "x", "vote": "a", "why": ["Looks"],
            "at": "2026-12-23T22:00:00.000Z"} | changes


def _body(raw: bytes) -> str:
    return f"text\n\n```qualms-votes\n{base64.urlsafe_b64encode(raw).decode().rstrip('=')}\n```\n"


def test_votes_survive_the_trip_and_are_stored_once(tmp_path):
    votes = decode(_body(gzip.compress(json.dumps([_vote()]).encode())))
    kept = clean(votes, SITE)
    assert kept[0]["a_model"] == "GSQ-IQ3_XXS" and kept[0]["task"] == "voxel_castle"  # taken from the run, not from the sender
    assert save("someone", kept, tmp_path) == 1
    assert save("someone", kept + clean([_vote(at="2026-12-23T23:00:00Z")], SITE), tmp_path) == 2


def test_bad_votes_are_dropped():
    bad = [_vote(a="nope"), _vote(vote="<b>"), _vote(at="soon"), _vote(why=3), {}, "text", None]
    assert clean(bad, SITE) == []
    assert clean([_vote(why=["Looks", "<script>"], extra="x")], SITE)[0]["why"] == ["Looks"]


def test_unreadable_issues_and_names_are_refused(tmp_path):
    for body in ("", _body(gzip.compress(b"[]")[:-9]), _body(gzip.compress(b"{}")), _body(gzip.compress(b"0" * 6_000_000))):
        with pytest.raises(ValueError):
            decode(body)
    with pytest.raises(ValueError):
        save("../x", [], tmp_path)
