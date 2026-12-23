import importlib.util
import json
from pathlib import Path

spec = importlib.util.spec_from_file_location("render_remote", Path(__file__).parent.parent / "benchmarks/quantbench/render_remote.py")
remote = importlib.util.module_from_spec(spec)
spec.loader.exec_module(remote)


def test_only_unrendered_builds_go_and_only_their_results_come_back(tmp_path):
    out, sent_to, back = tmp_path / "out", tmp_path / "sent", tmp_path / "back"
    for d in (out, back):
        (d / "gen/Q4").mkdir(parents=True)
    answer = json.dumps({"finish": "stop", "content": "x", "reasoning": "private"})
    for name in ("voxel_castle-0.html", "voxel_castle-0.json", "cyberpunk_train-0.html", "cyberpunk_train-0.render.json", "coin_change_dp-0.json", "monty_fall-0.json"):
        (out / "gen/Q4" / name).write_text(answer)
    sent = remote.pack(out, sent_to)
    assert [p.name for p in sent] == ["coin_change_dp-0.json", "voxel_castle-0.html"]
    assert "private" not in (sent_to / sent[0]).read_text()

    (back / "gen/Q4/voxel_castle-0.render.json").write_text('{"ok": true}')
    for name in ("voxel_castle-0-0.png", "voxel_castle-0-9.png", "other-0-0.png"):
        (back / "gen/Q4" / name).write_bytes(b"png")
    assert remote.unpack(back, out, sent) == [Path("gen/Q4/coin_change_dp-0.json")]
    assert [p.name for p in out.rglob("*.png")] == ["voxel_castle-0-0.png"]
