"""Tests for the shared run format and the site builder."""

import json
from pathlib import Path

import pytest

from qualms.publish import publish
from qualms.records import from_quantbench, problems
from qualms.site import build


def _job(tmp: Path) -> Path:
    out = tmp / "out"
    (out / "gen" / "BF16").mkdir(parents=True)
    (out / "prompts").mkdir()
    (out / "prompts" / "voxel_castle.txt").write_text("Build a castle")
    tiers = [{"label": "BF16", "repo": "org/m"}, {"label": "Q4", "repo": "org/m"}]
    (out / "spec.json").write_text(json.dumps({"model": "M", "tiers": tiers}))
    (out / "host.json").write_text(json.dumps({"gpu": "NVIDIA L4, 23034 MiB", "llama_cpp": "e5d71b5898c7"}))
    rows = [
        {"tier": "BF16", "stage": "fetch", "revision": "abc", "gb": 1.2},
        {"tier": "BF16", "stage": "kld", "arm": "BF16", "rc": 0, "kld_mean": 0.0},
        {"tier": "Q4", "stage": "kld", "arm": "Q4", "rc": 1},
        {"tier": "BF16", "stage": "gen", "prompt": "voxel_castle", "sample": 0, "tokens": 9, "closed": True},
        {"tier": "Q4", "stage": "gen", "prompt": "voxel_castle", "sample": 0, "error": "boom"},
    ]
    (out / "rows.jsonl").write_text("\n".join(map(json.dumps, rows)) + "\n")
    (out / "gen" / "BF16" / "voxel_castle-0.html").write_text("<html></html>")
    (out / "gen" / "BF16" / "voxel_castle-0-0.png").touch()
    (out / "gen" / "BF16" / "voxel_castle-0.render.json").write_text('{"ok": false}')
    return out


def test_quantbench_keeps_failures_and_drops_failed_scores(tmp_path: Path) -> None:
    run = from_quantbench(_job(tmp_path), "x", {"id": "r", "title": "R", "date": "2026-12-22"})
    assert problems(run) == []
    assert [s["error"] for s in run["samples"]] == [None, "boom"]
    assert run["samples"][0]["output"] == "x/gen/BF16/voxel_castle-0.html"
    assert run["samples"][0]["shots"] == ["x/gen/BF16/voxel_castle-0-0.png"]
    assert run["samples"][0]["checks"] == {"closed": True, "renders": False}
    assert run["samples"][0]["prompt_sha"] == run["samples"][1]["prompt_sha"]
    assert [f["tier"] for f in run["fidelity"]] == ["BF16"]
    assert run["models"]["BF16"]["revision"] == "abc"


def test_problems_reports_duplicates_and_missing_files(tmp_path: Path) -> None:
    run = from_quantbench(_job(tmp_path), "x", {"id": "r", "title": "R", "date": "2026-12-22"})
    run["samples"].append(run["samples"][0])
    found = problems(run, tmp_path)
    assert any("duplicate" in p for p in found) and any("missing file" in p for p in found)


def test_site_builds_and_every_published_file_exists(tmp_path: Path) -> None:
    assert build(tmp_path / "pages") == []
    assert (tmp_path / "pages" / "crtbench" / "index.html").is_file()
    assert all(t["prompt"] for t in json.loads((tmp_path / "pages/data/tasks.json").read_text()).values())


def test_site_reports_a_prompt_edited_after_a_run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("qualms.site.sent", lambda task: "edited")
    assert any("prompt of voxel_castle changed" in p for p in build(tmp_path / "pages"))


def test_site_refuses_to_replace_an_unrelated_folder(tmp_path: Path) -> None:
    (tmp_path / "keep.txt").write_text("mine")
    with pytest.raises(SystemExit):
        build(tmp_path)
    assert (tmp_path / "keep.txt").is_file()


def test_publish_copies_builds_and_refuses_to_overwrite(tmp_path: Path) -> None:
    out, site = _job(tmp_path), tmp_path / "site"
    with pytest.raises(SystemExit, match="missing title"):
        publish(out, site, "r", "", "2026-12-22")
    assert not (site / "runs/r").exists()
    publish(out, site, "r", "R", "2026-12-22")
    assert (site / "runs/r/gen/BF16/voxel_castle-0.html").is_file()
    assert json.loads((site / "data/r.json").read_text())["title"] == "R"
    assert not list(site.rglob("*.render.json"))
    with pytest.raises(SystemExit):
        publish(out, site, "r", "R", "2026-12-22")
