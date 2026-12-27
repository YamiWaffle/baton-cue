"""Create shuffled review material without exposing arm labels or usage."""
import json
from pathlib import Path
import random
import re
import sys

from cases import CASES


def prepare(folder):
    masked, key = {}, {}
    for name, case in CASES.items():
        arms = ["baseline", "skill"]
        random.SystemRandom().shuffle(arms)
        key[name] = arms
        masked[name] = dict(request=case.request, source=case.source, criteria=case.criteria)
        for label, arm in zip("AB", arms):
            raw = json.loads((folder / f"{name}-{arm}.json").read_text())
            item = {k: raw[k] for k in ("head", "tested", "final", "committed", "status", "artifacts", "report")}
            item["report"] = re.sub(r"waffle-[a-z-]+", "role", item["report"], flags=re.I)
            item["calls"] = []
            for call in raw["calls"]:
                cmd = call["command"]
                if "SKILL.md" in cmd and not re.search(r"git |check.py|unittest|brief.md", cmd):
                    continue
                call["command"] = re.sub(r'[^ ]*SKILL.md', 'document', cmd)
                item["calls"].append(call)
            masked[name][label] = item
    for filename, records in [("arm-map.json",key),("masked.json",masked)]:
        with (folder/filename).open("x") as out:
            json.dump(records,out,ensure_ascii=False,indent=2)


if __name__ == "__main__":
    prepare(Path(sys.argv[1]))
