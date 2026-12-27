"""Build the federal borrowing lookup exactly as docs/DEBT_METHOD.md says.

python3 outcome-debt.py [--source-dir <directory-of-the-Scorecard-ZIP>] [--output FILE]

Needs only Python's standard library. Anything not on disk is downloaded, and every
input must match its SHA-256.
"""
import argparse
import csv
import hashlib
import io
import json
import re
import urllib.request
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COLLEGES = ROOT / "data/college-fit/institutions.json"
COLLEGES_SHA256 = "9f72216a31b4a6542ede2381ae4a40ececd1b962423d99e3e005f8d89a0cb8c9"
COLLEGES_URL = "https://v2.collegefork.com/api/college-fit/2024/institutions"
SCORECARD = "Most-Recent-Cohorts-Institution_11022026.zip"
SCORECARD_SHA256 = "4c31be45bb6defc17a972a8084a88d3d7ba4a4044884ea9529c03c7570a7305d"
SCORECARD_URL = "https://ed-public-download.scorecard.network/downloads/" + SCORECARD
FIELDS = {"median": "GRAD_DEBT_MDN_SUPP", "borrowers": "GRAD_DEBT_N",
          "parentMedian": "PLUS_DEBT_INST_COMP_MD_SUPP", "parentStudents": "PLUS_DEBT_INST_COMP_N"}
MINIMUM = 30
# Campuses on our 2024 list that the Scorecard holds under a new federal ID, as the method explains.
RENUMBERED = {443331: 501488, 477039: 443331, 492607: 501549}
# Units and colleges per status, published in the method.
EXPECTED = {"published": (1824, 2043), "suppressed": (153, 153), "unavailable": (259, 259)}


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


def scorecard(folder):
    blob = pinned(folder and folder / SCORECARD, SCORECARD_URL, SCORECARD_SHA256)
    with zipfile.ZipFile(io.BytesIO(blob)) as archive:
        member, = [n for n in archive.namelist() if n.endswith(".csv") and "/" not in n]
        with archive.open(member) as raw:
            yield from csv.DictReader(io.TextIOWrapper(raw, encoding="utf-8-sig", newline=""))


def whole(text, where):
    if text in ("NA", "PS"):
        return None
    require(re.fullmatch(r"[0-9]+(\.0+)?", text), f"{where}: unexpected value {text!r}")
    return int(text.split(".")[0])


def rate(record):
    """A campus's borrowing rate in hundredths of a percent."""
    if record is None or record["PCTFLOAN"] in ("NA", "PS"):
        return None
    match = re.fullmatch(r"([01])(?:\.([0-9]{1,4}))?", record["PCTFLOAN"])
    require(match, f"{record['UNITID']}: unexpected rate {record['PCTFLOAN']!r}")
    value = int(match[1]) * 10_000 + int((match[2] or "").ljust(4, "0"))
    require(value <= 10_000, f"{record['UNITID']}: rate above 1")
    return value


def current(college, records):
    """The college's ID in the Scorecard."""
    unitid = RENUMBERED.get(college["unitid"], college["unitid"])
    if college["unitid"] in RENUMBERED:
        row = records[unitid]
        require((row["INSTNM"], row["CITY"], row["STABBR"]) == (college["name"], college["city"], college["state"]), f"{unitid}: not the same campus")
    return unitid


def places(rows):
    return [list(row) for row in sorted(rows, key=lambda row: (row[1], row[0]))]


def unit(opeid6, records, ours):
    """One output record. `records` are its Scorecard rows, `ours` its colleges on our list."""
    values = {key: {r[column] for r in records} for key, column in FIELDS.items()}
    require(all(len(v) <= 1 for v in values.values()), f"{opeid6}: campuses disagree")
    text = {key: next(iter(v), "NA") for key, v in values.items()}
    number = {key: whole(value, f"{opeid6} {key}") for key, value in text.items()}
    if opeid6 is None or text["median"] == "NA":
        status = "unavailable"
    elif text["median"] == "PS":
        status = "suppressed"
    else:
        require(number["borrowers"] is not None and number["borrowers"] >= MINIMUM, f"{opeid6}: median without enough borrowers")
        status = "published"
    if opeid6 is None:
        number = dict.fromkeys(number)
    rates = {int(r["UNITID"]): rate(r) for r in records}
    listed = {RENUMBERED.get(c["unitid"], c["unitid"]) for c in ours}
    return {"opeid6": opeid6, "status": status,
            **number,
            "allBachelors": all(r["PREDDEG"] == "3" for r in records) if records else None,
            "operating": any(r["CURROPER"] == "1" for r in records if int(r["UNITID"]) in listed) if records else None,
            "colleges": places((c["unitid"], c["name"], c["state"], rates.get(RENUMBERED.get(c["unitid"], c["unitid"]))) for c in ours),
            "otherCampuses": places((int(r["UNITID"]), r["INSTNM"], r["STABBR"]) for r in records if int(r["UNITID"]) not in listed)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path)
    parser.add_argument("--output", type=Path, default=ROOT / "data/outcomes/debt-2026.json" if COLLEGES.exists() else Path("debt-2026.json"))
    args = parser.parse_args()
    colleges = json.loads(pinned(COLLEGES, COLLEGES_URL, COLLEGES_SHA256))
    records, groups = {}, defaultdict(list)
    for row in scorecard(args.source_dir):
        unitid = int(row["UNITID"])
        require(unitid not in records, f"{unitid}: duplicate UNITID")
        records[unitid] = row
        if re.fullmatch(r"[0-9]{6}", row["OPEID6"]):
            groups[row["OPEID6"]].append(row)
    shared, units = defaultdict(list), []
    for college in colleges:
        row = records.get(current(college, records))
        if row and row["OPEID6"] in groups:
            shared[row["OPEID6"]].append(college)
        else:
            units.append(unit(None, [row] if row else [], [college]))
    units += [unit(opeid6, groups[opeid6], ours) for opeid6, ours in shared.items()]
    order = list(EXPECTED)
    units.sort(key=lambda u: (u["colleges"][0][1], u["colleges"][0][0]))
    tally = {s: (sum(u["status"] == s for u in units), sum(len(u["colleges"]) for u in units if u["status"] == s)) for s in order}
    require(tally == EXPECTED, f"Unexpected counts: {tally}")
    once = Counter(c[0] for u in units for c in u["colleges"])
    require(once == Counter(c["unitid"] for c in colleges) and max(once.values()) == 1, "A college is missing or repeated")
    text = "[\n" + ",\n".join(json.dumps(u, ensure_ascii=False, separators=(",", ":"), allow_nan=False) for u in units) + "\n]\n"
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(text.encode())
    print(tally, len(text.encode()), "bytes")
    print("sha256", hashlib.sha256(text.encode()).hexdigest())


if __name__ == "__main__":
    main()
