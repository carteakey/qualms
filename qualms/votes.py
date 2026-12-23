"""Save votes sent from the Compare page as a GitHub issue: python -m qualms.votes <event.json>

Run by .github/workflows/votes.yml. The issue text is untrusted, so only known fields with known values are kept. Votes are
merged into site/votes/<GitHub name>.json, so sending twice, or from another browser, loses and doubles nothing.
"""

import base64
import json
import re
import sys
import zlib
from datetime import datetime
from pathlib import Path

from .records import Json

ROOT = Path(__file__).resolve().parent.parent
WHY = {"Works", "Looks", "Feel", "Detail", "Ideas", "Writing"}
MAX_BYTES = 5_000_000


def decode(body: str) -> list[Json]:
    found = re.search(r"```qualms-votes\s+([\w-]+)\s+```", body)
    if not found:
        raise ValueError("no votes in this issue")
    code = found[1]
    unpack = zlib.decompressobj(wbits=31)
    raw = unpack.decompress(base64.urlsafe_b64decode(code + "=" * (-len(code) % 4)), MAX_BYTES)
    if not unpack.eof:
        raise ValueError("the votes are cut off or too large")
    votes = json.loads(raw)
    if not isinstance(votes, list):
        raise ValueError("the votes are not a list")
    return votes


def clean(votes: list[Json], site: Path) -> list[Json]:
    """The votes that name two real samples of one task, with nothing but the known fields."""
    runs = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((site / "data").glob("*.json"))]
    samples = {(r["id"], s["id"]): s for r in runs for s in r["samples"]}
    good = []
    for v in votes:
        try:
            a, b = samples[v["run"], v["a"]], samples[v["run"], v["b"]]
            at = datetime.fromisoformat(v["at"].replace("Z", "+00:00")).isoformat()
            if a["task"] != b["task"] or v["vote"] not in ("a", "b", "tie", "bad"):
                continue
            out = {"run": v["run"], "task": a["task"], "a": a["id"], "b": b["id"], "a_model": a["model"], "b_model": b["model"],
                   "vote": v["vote"], "why": sorted(WHY & set(v["why"])), "at": at}
            if "ranking" in v:
                out["ranking"] = int(v["ranking"])
            good.append(out)
        except (KeyError, TypeError, ValueError, AttributeError):
            continue
    return good


def save(name: str, votes: list[Json], site: Path) -> int:
    """Merge into the person's file. Returns how many are stored."""
    if not re.fullmatch(r"[A-Za-z0-9-]{1,39}", name):
        raise ValueError("not a GitHub name")
    path = site / "votes" / f"{name}.json"
    old = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else []
    merged = {(v["run"], v["a"], v["b"], v["at"]): v for v in old + votes}
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(sorted(merged.values(), key=lambda v: v["at"]), indent=1) + "\n", encoding="utf-8")
    return len(merged)


if __name__ == "__main__":
    issue = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))["issue"]
    sent = decode(issue["body"] or "")
    kept = clean(sent, ROOT / "site")
    print(f"Saved {len(kept)} of {len(sent)} votes. {save(issue['user']['login'], kept, ROOT / 'site')} are stored in total.")
