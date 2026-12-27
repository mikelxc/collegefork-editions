"""Build the Pell graduation figures exactly as docs/PELL_GRADUATION_METHOD.md says.

python3 outcome-pell.py [--source-dir <directory-of-the-IPEDS-ZIPs>] [--output FILE]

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
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GRADUATION = ROOT / "data/outcomes/graduation-2024.json"
GRADUATION_URL = "https://v2.collegefork.com/api/outcomes/graduation-2024"
GRADUATION_SHA256 = "43b935a56ad06ab46c7dcc9b692bccea961d709498e586f714d8e995f5395a9a"
BASE = "https://nces.ed.gov/ipeds/complete-data-files/"
CURRENT = ("GR2024_PELL_SSL.zip", "gr2024_pell_ssl.csv", "b04310ebdd028fd490307ab37d0b7ffd667e2006e73c60759268f171c7a226a7")
PREVIOUS = ("GR2023_PELL_SSL.zip", "gr2023_pell_ssl_rv.csv", "e3a29e7eae0a01eb005e62ee0c6d14fefd565d15a5535924a74ea5c50ee726a7")
GROUPS, COUNTS = ("PG", "SS", "NR", "TT"), ("CMBAC", "ADJCT")
MINIMUM = 100
EXPECTED = {"unavailable": 521, "estimate": 1, "none": 78, "small": 739, "reported": 1116}
EXPECTED_PREVIOUS = {"unavailable": 536, "none": 83, "reported": 1836}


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


def cohort(source, folder, totals):
    """Each college's status and counts. `totals` holds the graduation file's own counts."""
    name, member, sha256 = source
    blob = pinned(folder and folder / name, f"{BASE}{name}?download=1", sha256)
    result = {}
    with zipfile.ZipFile(io.BytesIO(blob)) as archive:
        actual, = [n for n in archive.namelist() if n.lower() == member]
        reader = csv.DictReader(io.TextIOWrapper(archive.open(actual), encoding="utf-8-sig", newline=""))
        reader.fieldnames = [field.strip().upper() for field in reader.fieldnames]
        for row in reader:
            unitid = int(row["UNITID"])
            if unitid not in totals or row["PSGRTYPE"].strip() != "2":
                continue
            require(unitid not in result, f"{unitid}: two records")
            counts, estimated = {}, False
            for group in GROUPS:
                for field in COUNTS:
                    text, flag = row[group + field].strip(), row["X" + group + field].strip()
                    require(text.isdecimal(), f"{unitid} {group}{field}: unexpected count {text!r}")
                    require(flag and flag in "RZCJKLNP", f"{unitid} {group}{field}: unexpected flag {flag!r}")
                    require(flag != "Z" or int(text) == 0, f"{unitid} {group}{field}: a nonzero implied zero")
                    estimated |= flag in "JKLNP"
                    counts[group, field] = int(text)
                require(counts[group, "CMBAC"] <= counts[group, "ADJCT"], f"{unitid} {group}: more completers than students")
            pell, loan, neither, everyone = (tuple(counts[g, f] for f in COUNTS) for g in GROUPS)
            other = tuple(a + b for a, b in zip(loan, neither))
            require(tuple(a + b for a, b in zip(pell, other)) == everyone, f"{unitid}: groups do not add up")
            require(everyone == totals[unitid], f"{unitid}: differs from the graduation file")
            status = "estimate" if estimated else "none" if pell[1] == 0 else "reported"
            result[unitid] = status, pell, other
    require(set(result) == {i for i, total in totals.items() if total != (None, None)}, f"{name}: missing or extra records")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path)
    parser.add_argument("--output", type=Path, default=ROOT / "data/outcomes/pell-graduation-2024.json" if GRADUATION.exists() else Path("pell-graduation-2024.json"))
    args = parser.parse_args()
    colleges = json.loads(pinned(GRADUATION, GRADUATION_URL, GRADUATION_SHA256))
    now = cohort(CURRENT, args.source_dir, {c["unitid"]: (c["completers"], c["cohort"]) for c in colleges})
    before = cohort(PREVIOUS, args.source_dir, {c["unitid"]: (c["previousCompleters"], c["previousCohort"]) for c in colleges})
    absent = "unavailable", (None, None), (None, None)
    records = []
    for college in sorted(colleges, key=lambda c: c["unitid"]):
        status, pell, other = now.get(college["unitid"], absent)
        earlier, previous, _ = before.get(college["unitid"], absent)
        if status == "reported" and pell[1] < MINIMUM:
            status = "small"
        records.append({"unitid": college["unitid"], "name": college["name"], "state": college["state"], "status": status,
                        "completers": pell[0], "cohort": pell[1], "otherCompleters": other[0], "otherCohort": other[1],
                        "previousStatus": earlier, "previousCompleters": previous[0], "previousCohort": previous[1]})
    tally, tally_before = (Counter(r[key] for r in records) for key in ("status", "previousStatus"))
    require(tally == EXPECTED and tally_before == EXPECTED_PREVIOUS, f"Unexpected counts: {tally} {tally_before}")
    text = "[\n" + ",\n".join(json.dumps(r, ensure_ascii=False, separators=(",", ":"), allow_nan=False) for r in records) + "\n]\n"
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(text.encode())
    print(dict(tally), len(text.encode()), "bytes")
    print("sha256", hashlib.sha256(text.encode()).hexdigest())


if __name__ == "__main__":
    main()
