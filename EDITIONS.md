# Editions, corrections and rebuilding

Rules for how an edition is published, corrected and challenged. Challenges go in this repository's issues. Proposed corrections are pull requests.

The freeze commits below are in CollegeFork's private development repository, so outsiders cannot check them. The hashes can be checked by anyone.

## Editions

An edition fixes a method and a set of federal records. Each published revision of it has a permanent address holding its data, method, program and a list of its input files, all with SHA-256 hashes. These are the first revisions:

| Edition | Method frozen at | Data file SHA-256 |
|---|---|---|
| Graduation 2024 | `2271160` | `43b935a56ad06ab46c7dcc9b692bccea961d709498e586f714d8e995f5395a9a` |
| Pell graduation 2024 | `c11a9f2` | `ef5a4a115201093e5cf6fc2e4c383e4096ee466a71ccec309f852594219cc595` |
| Earnings 2026 | `74fa052`, corrected | `812ea67a08b2f6d98c9f4e06c654a1f38c5d859a5318bcdd8adf828771825ec6` |
| Federal borrowing 2026 | `bf3af4e`, corrected | `a1c423883056fc0dce521676c00954628e1a62f8470794c85c04170bcba375e2` |

- A method is frozen before anyone looks at a list made with it.
- A published revision never changes and stays available. The edition's main address serves the latest one.
- A correction makes a new revision. It never replaces the old file.
- A new question, population, calculation rule or federal data release makes a new edition.
- Clearer wording that leaves the data file byte for byte the same is a documentation change, listed in the change log.
- Each revision keeps copies of its inputs, with their source address, retrieval date and hash, where the source's terms allow it. The Pell file is built from one exact graduation file, and the others from one exact list of colleges, so those are kept too.

## Rebuild an edition

From this repository, with nothing downloaded:

```sh
python3 scripts/outcome-graduation.py --source-dir inputs --output graduation.json
python3 scripts/outcome-pell.py --source-dir inputs --output pell.json
python3 scripts/outcome-earnings.py --source-dir inputs --output earnings.json
python3 scripts/outcome-debt.py --source-dir inputs --output borrowing.json
```

Or from the website. You need Python 3 and nothing else. Each edition publishes its data, `/method` and `/program` under its address. For graduation:

```sh
curl -o outcome-graduation.py https://v2.collegefork.com/api/outcomes/graduation-2024/program
python3 outcome-graduation.py --output graduation.json
```

The program downloads the federal files, stops if any of them has changed, and prints the SHA-256 of its result. Hash the file yourself as well, with `shasum -a 256 graduation.json` on a Mac, `sha256sum graduation.json` on Linux or `certutil -hashfile graduation.json SHA256` on Windows, and compare it with the table above. The other addresses are `pell-graduation-2024`, `earnings-2026` and `debt-2026`.

A stronger test is to write your own program from the method alone. Two programs written separately from each method already agree. If yours does not, either the method is unclear or one of us is wrong, and both are worth reporting.

## Challenge a result

Say which edition and college, what you think is wrong, and the public source that shows it. One of these applies:

| Finding | What happens |
|---|---|
| We broke our own method, or used the wrong record | We publish a new revision |
| The method is unclear, and the result is the same either way | We clarify the wording |
| The method is unclear, and the result depends on the reading | We publish our decision and reasons. If results change, that is a new revision |
| The method asks the wrong question or uses a poor rule | We publish the argument and our answer. Any change waits for the next edition |
| The federal source is wrong | We put a warning with the source on the page. We do not replace federal figures with our own. An official revised release makes a new edition |

Each correction lists the colleges affected, the cause, what changed, the old and new hashes with links to both files, and the date we decided.

Every substantive challenge gets a public answer, including the ones we reject. Challenges are public as soon as they are sent, so leave out personal information and private student records. We remove inappropriate posts and link duplicates to the original. Colleges get no special route.

## The trial correction

Goal 4 passes when an outside reviewer rebuilds an edition and completes a trial correction without changing the original. The [exercise](exercise) folder holds a real mistake: an early version of the borrowing file, never released, gave campuses with changed federal IDs the wrong records. The reviewer reproduces that file, corrects the campus list on their own, and should arrive at the published `a1c42388…`. We publish what they found and our reply.

## Change log

| Date | Edition | Change |
|---|---|---|
| 26 December 2026 | Earnings, borrowing | Before release: three campuses had new federal IDs, and one old ID now names another campus. No amount changed. See "Changed federal IDs" in the [earnings method](docs/EARNINGS_METHOD.md) |
| 26 December 2026 | College Filter 2025 | Two West Coast University campuses had the wrong figures or none, for the same reason. The institutions file changed from `11074953…` to `b21d37ca…`. Both files are in [archive](archive/college-filter-2025) |
| 26 December 2026 | Graduation 2024 | On Windows the program wrote different line endings, so the file did not match the hash it printed. Fixed in the program here. The data is unchanged |
