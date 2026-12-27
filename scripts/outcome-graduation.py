"""Build the six-year graduation ranking exactly as docs/GRADUATION_METHOD.md says.

python3 outcome-graduation.py [--source-dir <directory-of-IPEDS-ZIPs>] [--output FILE]

Needs only Python's standard library. Anything not on disk is downloaded, and every
input must match its SHA-256.
"""
import argparse
import csv
import hashlib
import io
import json
import urllib.request
import zipfile
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://nces.ed.gov/ipeds/complete-data-files/"
COLLEGES = ROOT / "data/college-fit/institutions.json"
COLLEGES_SHA256 = "9f72216a31b4a6542ede2381ae4a40ececd1b962423d99e3e005f8d89a0cb8c9"
COLLEGES_URL = "https://v2.collegefork.com/api/college-fit/2024/institutions"
SOURCES = {
    "GR2024": ("gr2024.csv", "7cd2cc6bf10920c4f2eded5e7f8887602f11e84abddba3aa5267334d6c69c205"),
    "DRVGR2024": ("drvgr2024.csv", "a76510be4a973d85f9201c8ea0bb5a1211c1143ea54ca971d5aec80e412355a8"),
    "GR2023": ("gr2023_RV.csv", "59b69f36561aec769695cd5bad9478c53084641c2df36835f13e78c6bd28b6ea"),
    "DRVGR2023": ("drvgr2023_RV.csv", "34c598b252e9fb0119acb863e465698bee8484f2e74ac09d26d8379edc045360"),
}
MINIMUM = 100
# Each total and the types that must add up to it.
SUMS = {8: (9, 16, 43, 44), 9: (10, 11, 12), 12: (13, 14, 15)}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def pinned(path, url, sha256):
    if path and path.exists():
        blob = path.read_bytes()
    else:
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(request, timeout=180) as response:
            blob = response.read()
    require(hashlib.sha256(blob).hexdigest() == sha256, f"SHA-256 mismatch: {url}")
    return blob


def table(name, folder):
    member, sha256 = SOURCES[name]
    blob = pinned(folder and folder / (name + ".zip"), BASE + name + ".zip?download=1", sha256)
    with zipfile.ZipFile(io.BytesIO(blob)) as archive, archive.open(member) as raw:
        for row in csv.DictReader(io.TextIOWrapper(raw, encoding="utf-8-sig", newline="")):
            yield {key.strip().upper(): value.strip() for key, value in row.items()}


def cohort_year(year, unitids, folder):
    """Return {unitid: (completers, cohort, reported)} after every check passes."""
    published = {int(r["UNITID"]): r["GBA6RTT"] for r in table(f"DRVGR{year}", folder)}
    counts, flags = defaultdict(dict), {}
    for row in table(f"GR{year}", folder):
        unitid, kind = int(row["UNITID"]), int(row["GRTYPE"])
        if unitid not in unitids or (row["SECTION"], row["COHORT"]) != ("2", "2"):
            continue
        where = f"GR{year} {unitid} type {kind}"
        require(kind not in counts[unitid], where + ": duplicate row")
        require(row["GRTOTLT"].isdigit(), where + ": blank or negative count")
        counts[unitid][kind] = int(row["GRTOTLT"])
        flags[unitid, kind] = row["XGRTOTLT"]
    result = {}
    for unitid in unitids:
        rate = published.get(unitid, "")
        if 8 not in counts.get(unitid, {}):
            require(not rate and unitid not in counts, f"GR{year} {unitid}: published rate or counts without a cohort")
            continue
        have = counts[unitid]
        for total, parts in SUMS.items():
            require(have.get(total, 0) == sum(have.get(p, 0) for p in parts), f"GR{year} {unitid}: type {total} does not add up")
        cohort, completers = have[8], have.get(12, 0)
        require(0 < cohort >= completers, f"GR{year} {unitid}: impossible counts")
        require(rate.isdigit() and (200 * completers + cohort) // (2 * cohort) == int(rate), f"GR{year} {unitid}: differs from the published rate")
        reported = all(flags.get((unitid, kind), "R") == "R" for kind in (8, 12))
        result[unitid] = (completers, cohort, reported)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path)
    parser.add_argument("--output", type=Path, default=ROOT / "data/outcomes/graduation-2024.json" if COLLEGES.exists() else Path("graduation-2024.json"))
    args = parser.parse_args()
    colleges = {c["unitid"]: c for c in json.loads(pinned(COLLEGES, COLLEGES_URL, COLLEGES_SHA256))}
    now, before = (cohort_year(year, colleges.keys(), args.source_dir) for year in (2024, 2023))
    rows = []
    for unitid, college in colleges.items():
        completers, cohort, reported = now.get(unitid, (None, None, None))
        old_completers, old_cohort, old_reported = before.get(unitid, (None, None, None))
        status = "unavailable" if cohort is None else "estimate" if not reported else "small" if cohort < MINIMUM else "ranked"
        rows.append({"unitid": unitid, "name": college["name"], "state": college["state"], "status": status, "rank": None,
                     "completers": completers, "cohort": cohort,
                     "previousStatus": "unavailable" if old_cohort is None else "reported" if old_reported else "estimate",
                     "previousCompleters": old_completers, "previousCohort": old_cohort})
    tally = Counter(Fraction(r["completers"], r["cohort"]) for r in rows if r["status"] == "ranked")
    ranks, next_rank = {}, 1
    for rate in sorted(tally, reverse=True):
        ranks[rate], next_rank = next_rank, next_rank + tally[rate]
    for row in rows:
        if row["status"] == "ranked":
            row["rank"] = ranks[Fraction(row["completers"], row["cohort"])]
    order = ["ranked", "small", "estimate", "unavailable"]
    rows.sort(key=lambda r: (order.index(r["status"]), r["rank"] or 0, r["name"], r["unitid"]))
    text = "[\n" + ",\n".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in rows) + "\n]\n"
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(text.encode())
    print(dict(Counter(r["status"] for r in rows)), "previous", dict(Counter(r["previousStatus"] for r in rows)))
    print("sha256", hashlib.sha256(text.encode()).hexdigest())


if __name__ == "__main__":
    main()
