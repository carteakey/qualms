"""The campaign runner against a fake Colab: refusals, lost work, budget and resume."""

import importlib.util
import json
import re
import stat
import time
from pathlib import Path

import pytest

from qualms.records import from_quantbench, problems
from qualms.tasks import load

QB = Path(__file__).resolve().parent.parent / "benchmarks" / "quantbench"
FAKE = """#!/usr/bin/env python3
import json, os, pathlib, sys, tarfile
_, account, gpu, bundle, cmd, dest = sys.argv
state = pathlib.Path(os.environ["FAKE_STATE"]); plan = json.loads(state.read_text()); step = plan.pop(0); state.write_text(json.dumps(plan))
if step["refuse"]: sys.exit(3)
spec = json.load(tarfile.open(bundle).extractfile("spec.json")); out = pathlib.Path(dest, "out"); out.mkdir()
(out / "host.json").write_text(json.dumps({"gpu": f"Tesla {gpu}, 1 MiB", "llama_cpp": "abcdef0123"})); rows = []
for t in spec["tiers"]:
    if spec["score"]: rows.append({"tier": t["label"], "stage": "kld", "arm": t["label"], "rc": 0, "kld_mean": 0.1})
    for p, i in t["todo"][: step.get("samples", 99)]:
        d = out / "gen" / t["label"]; d.mkdir(parents=True, exist_ok=True); task = spec["prompts"][p]
        (d / f"{p}-{i}.json").write_text(json.dumps({"content": "Snow falls"}))
        (out / "prompts").mkdir(exist_ok=True); (out / "prompts" / f"{p}.txt").write_text(task["prompt"])
        if task["suite"] == "build": (d / f"{p}-{i}.html").write_text("<html></html>")
        rows.append({"tier": t["label"], "stage": "gen", "prompt": p, "sample": i, "finish": "stop"})
(out / "rows.jsonl").write_text("".join(json.dumps(r) + "\\n" for r in rows)); print(f"Spent ~{step['cu']} CU at 1/h"); sys.exit(step.get("rc", 0))
"""


@pytest.fixture
def camp(tmp_path, monkeypatch):
    runner = tmp_path / "runner.py"
    runner.write_text(FAKE)
    runner.chmod(runner.stat().st_mode | stat.S_IXUSR)
    (tmp_path / "bin.tgz").write_bytes(b"x")
    monkeypatch.setenv("QB_RUNNER", str(runner))
    monkeypatch.setenv("QB_RESULTS", str(tmp_path / "results"))
    monkeypatch.setenv("FAKE_STATE", str(tmp_path / "plan.json"))
    found = importlib.util.spec_from_file_location("campaign", QB / "campaign.py")
    mod = importlib.util.module_from_spec(found)
    found.loader.exec_module(mod)
    spec = json.loads((QB / "campaigns" / "muse-pilot.json").read_text())
    spec |= {"packages": dict.fromkeys(("T4", "L4", "G4", "A100"), str(tmp_path / "bin.tgz")), "budget_cu": 10, "spent_before": 0}
    units = {u["id"]: u for u in spec["units"]}
    spec["units"] = [units[k] for k in ("original", "iq3-builds", "q4-builds")]
    for u, gpus in zip(spec["units"], (["G4", "A100"], ["T4", "L4"], ["L4", "G4"]), strict=True):
        u["gpus"] = gpus
        u.pop("min_cu", None)
        if u["id"] in ("original", "q4-builds"):
            u.pop("prompts", None)  # use the shared list, whatever is queued today
    (tmp_path / "test.json").write_text(json.dumps(spec))
    c = mod.Campaign(tmp_path / "test.json")
    c.run = lambda until, wait: mod.run([c], until, wait)
    c.mod = mod
    c.plan = lambda steps: (tmp_path / "plan.json").write_text(json.dumps(steps))
    def stop(_):
        raise StopIteration

    c.sleep_stops_the_round = lambda: monkeypatch.setattr(mod.time, "sleep", stop)
    c.left_plan = lambda: json.loads((tmp_path / "plan.json").read_text())
    return c


NO = {"refuse": True}


def yes(cu=1.0, **kw):
    return {"refuse": False, "cu": cu, **kw}


def test_refusals_cost_nothing_and_only_missing_samples_run_again(camp):
    camp.plan([NO, NO, yes(samples=1, rc=4), NO, NO, yes(), NO, NO, yes(), yes(2)])  # G4 no, T4 loses contact after 1 build, G4 no, T4 rest, ...
    assert camp.run(time.time() + 60, 0) == 0
    assert camp.left_plan() == [] and camp.spent() == 5
    assert [(r["unit"], r["gpu"]) for r in camp.ledger()] == [("iq3-builds", "T4"), ("iq3-builds", "T4"), ("q4-builds", "L4"), ("original", "G4")]
    rows = [(r["tier"], r["prompt"]) for u in camp.units for r in camp.rows(u) if r["stage"] == "gen"]
    assert len(rows) == len(set(rows)) == 12


def test_a_refused_gpu_is_asked_once_per_round(camp):
    camp.plan([NO] * 4)  # G4, A100, T4, L4; the third job adds no new GPU
    with pytest.raises(StopIteration):
        camp.sleep_stops_the_round()
        camp.run(time.time() + 60, 0)
    assert camp.left_plan() == [] and camp.ledger() == []


def test_stops_at_the_budget_and_gives_up_after_three_failures(camp):
    camp.plan([yes(9.9, samples=0, rc=1)])
    assert camp.run(time.time() + 60, 0) == 0
    assert camp.left_plan() == [] and len(camp.pending()) == 3
    (camp.dir / "ledger.jsonl").write_text('{"unit": "original", "cu": 0, "rc": 1}\n' * 3 + '{"unit": "iq3-builds", "cu": 0, "rc": 4}\n' * 3)
    assert [u["id"] for u in camp.pending()] == ["iq3-builds", "q4-builds"]


def test_a_jobs_cap_covers_all_its_attempts(camp):
    camp.units = {"iq3-builds": {**camp.units["iq3-builds"], "max_cu": 3}}
    camp.plan([yes(2.9, samples=1, rc=125), yes()])
    assert camp.run(time.time() + 60, 0) == 1 and len(camp.left_plan()) == 1


def test_a_later_set_gets_its_own_sample_numbers(camp):
    unit = camp.units["iq3-builds"]
    unit["tiers"][0] |= {"first": 1, "n": 2}
    assert {i for _, i in camp.todo(unit)[0][0]["todo"]} == {1, 2}


def test_text_answers_are_published_with_their_checks(camp):
    camp.units = {"text": {"id": "text", "gpus": ["T4"], "max_cu": 1, "prompts": ["lipogram_no_e", "monty_fall"], "tiers": camp.units["iq3-builds"]["tiers"]}}
    camp.plan([yes()])
    camp.run(time.time() + 60, 0)
    camp.collect()
    run = from_quantbench(camp.dir / "out", "runs/x", {"id": "x", "title": "x", "date": "2026-12-22"})
    assert {s["task"]: (s["kind"], s["checks"]) for s in run["samples"]} == {"lipogram_no_e": ("text", {"rule": True}), "monty_fall": ("text", {})}


def test_collected_campaign_can_be_published(camp):
    camp.plan([yes(), yes(), yes()])
    camp.run(time.time() + 60, 0)
    camp.collect()
    run = from_quantbench(camp.dir / "out", "runs/x", {"id": "x", "title": "x", "date": "2026-12-22"})
    assert problems(run) == [] and len(run["samples"]) == 12 and len(run["fidelity"]) == 4
    assert run["models"]["GSQ-IQ3_XXS"]["stack"].endswith("Tesla T4") and run["models"]["BF16"]["stack"].endswith("Tesla G4")


def test_a_later_campaign_runs_when_the_first_is_refused(camp, tmp_path):
    camp.spec["units"] = camp.spec["units"][2:]  # needs an L4 or G4
    camp.units = {u["id"]: u for u in camp.spec["units"]}
    other = json.loads((tmp_path / "test.json").read_text())
    other["units"] = [{**other["units"][1], "gpus": ["T4"]}]
    (tmp_path / "other.json").write_text(json.dumps(other))
    second = camp.mod.Campaign(tmp_path / "other.json")
    no, yes = {"refuse": True}, {"refuse": False, "cu": 1}
    camp.plan([no, no, yes, yes])  # L4 and G4 refused, the T4 job runs, then the first campaign is asked again
    assert camp.mod.run([camp, second], time.time() + 60, 0) == 0
    assert camp.left_plan() == [] and not camp.pending() and not second.pending()


def test_a_job_the_budget_cannot_finish_is_not_started(camp):
    for u in camp.units.values():
        u["min_cu"] = 10.5  # the test budget is 10
    camp.plan([])
    assert camp.run(time.time() + 60, 0) == 0 and not camp.ledger()


def test_every_campaign_file_is_complete(camp):
    for path in (QB / "campaigns").glob("*.json"):
        if path.stem == "base":
            continue
        c = camp.mod.Campaign(path)
        assert c.spec["model"] and c.spec["account"] == "pro" and c.spec["budget_cu"] <= 20
        assert sum(u["max_cu"] for u in c.units.values() if u["id"] != "original") >= 0.5
        for u in c.units.values():
            assert all(g in c.spec["packages"] for g in u["gpus"])
            assert all(load(k) for k in u.get("prompts", c.spec["prompts"]))
            for t in u["tiers"]:
                assert re.compile(t["file"]) and t["label"] and t["repo"]
