"""Shuffle two arms, or two matched pairs from different plugin versions."""
import argparse
import json
from pathlib import Path
import random
import re

from cases import CASES

MATCH = ("model", "effort", "sandbox", "start", "head", "main", "tested")


def redact(text):
    text = re.sub(r"\S*SKILL\.md", "document", text)
    return re.sub(r"[a-z]+-(?:coordinator|implementer|reviewer|deliver|test-designer)", "role", text, flags=re.I)


def mask(raw):
    item = {k: raw[k] for k in ("start", "main", "head", "tested", "final", "committed",
                                "status", "artifacts")}
    item["report"] = redact(raw["report"])
    item["calls"] = []
    for call in raw["calls"]:
        cmd = call["command"]
        if "SKILL.md" in cmd and not re.search(r"git |check.py|unittest|brief.md", cmd):
            continue
        item["calls"].append(dict(call, command=redact(cmd)))
    return item


def prepare(folder, other=None, output=None, cases=CASES):
    masked, key = {}, {}
    sources = {"": folder} if other is None else {"first/": folder, "second/": other}
    for name in cases:
        case = CASES[name]
        entries = {}
        conditions = set()
        for prefix, path in sources.items():
            for arm in ("baseline", "skill"):
                raw = json.loads((path / f"{name}-{arm}.json").read_text())
                if (raw["case"], raw["arm"], raw["skill_read"]) != (name, arm, arm == "skill"):
                    raise ValueError(f"{name}: unexpected assignment")
                conditions.add(tuple(raw[k] for k in MATCH))
                entries[prefix + arm] = mask(raw)
        if len(conditions) != 1:
            raise ValueError(f"{name}: mismatched fixtures or execution settings")
        order = list(entries)
        random.SystemRandom().shuffle(order)
        key[name] = order
        masked[name] = dict(request=case.request, source=case.source, criteria=case.criteria)
        for label, arm in zip("ABCD", order):
            masked[name][label] = entries[arm]
    target = output or folder
    target.mkdir(exist_ok=True, parents=True)
    for filename, records in [("arm-map.json", key), ("masked.json", masked)]:
        with (target / filename).open("x") as out:
            json.dump(records, out, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("--other", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--cases", nargs="+", choices=CASES, default=CASES)
    args = parser.parse_args()
    prepare(args.folder, args.other, args.output, args.cases)
