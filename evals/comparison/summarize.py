"""Aggregate published metrics or validate them against local model traces."""
import argparse
import csv
import json
from pathlib import Path
import re

from cases import CASES, ORIGINAL

DEFAULT = Path(__file__).resolve().parents[1] / "reports/0.6.1"
ARMS = ("baseline", "skill")
FIELDS = ("case", "arm", "input", "cached", "output", "seconds", "commands")


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def extract(folder, keys=CASES):
    revisions = set()
    for key in keys:
        pair = []
        for arm in ARMS:
            d = json.loads((folder / f"{key}-{arm}.json").read_text())
            if d["case"] != key or d["arm"] != arm or d["skill_read"] != (arm == "skill"):
                raise ValueError(f"{key}-{arm}: check assignment and skill exposure")
            revisions.add(d["plugin_revision"])
            if len(revisions) != 1:
                raise ValueError(f"{key}: mixed plugin versions in the same run")
            pair.append([d[k] for k in ("model", "effort", "sandbox", "plugin_revision",
                                        "start", "head", "main", "tested")])
            u = d["usage"]
            yield (key, arm, u["input_tokens"], u["cached_input_tokens"],
                   u["output_tokens"], d["seconds"], len(d["calls"]))
        if pair[0] != pair[1]:
            raise ValueError(f"{key}: unmatched conditions")


def summarize(folder, raw=None, export=False):
    rows = read_csv(folder / "scores.csv")
    keys = ORIGINAL if folder.name in {"0.5.0", "0.6.0", "0.6.0-forward"} else tuple(CASES)
    if len(rows) != len(keys) or {r["case"] for r in rows} != set(keys):
        raise ValueError("Expected one score row per case")
    path = folder / "metrics.csv"
    traces = None
    if raw or not path.exists() or export:
        traces = list(extract(raw or folder, keys))
    if export:
        with path.open("x", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(FIELDS)
            writer.writerows(traces)
    if path.exists():
        metrics = [(r["case"], r["arm"], int(r["input"]), int(r["cached"]),
                    int(r["output"]), float(r["seconds"]), int(r["commands"]))
                   for r in read_csv(path)]
        if traces is not None and sorted(metrics) != sorted(traces):
            raise ValueError("Published metrics differ from local traces")
    else:
        metrics = traces
    data = {(key, arm): values for key, arm, *values in metrics}
    if len(data) != len(metrics) or data.keys() != {(k, a) for k in keys for a in ARMS}:
        raise ValueError("Expected one metric row per case and arm")
    totals = {}
    for row in rows:
        key = row["case"]
        for arm in ARMS:
            bits = row[arm]
            if not re.fullmatch("[01]{4}", bits):
                raise ValueError(f"{key}-{arm}: score each of the four criteria")
            n, cached, output, seconds, commands = data[key, arm]
            values = [bits.count("1"), int(bits == "1111"), 1, n, cached, n-cached,
                      output, seconds, commands]
            for group in (CASES[key].role, "total"):
                sums = totals.setdefault((group, arm), [0] * len(values))
                for i, value in enumerate(values):
                    sums[i] += value
    print("role arm points full cases input cached uncached output seconds commands")
    for label in sorted(totals):
        print(*label, *(round(v, 2) for v in totals[label]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, nargs="?", default=DEFAULT, help="Directory containing scores.csv")
    parser.add_argument("--raw", type=Path, help="Check original JSON records and compare with published metrics")
    parser.add_argument("--export", action="store_true", help="Create metrics.csv from JSON without overwriting")
    args = parser.parse_args()
    summarize(args.folder, args.raw, args.export)
