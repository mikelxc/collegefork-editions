# Graduation of Pell Grant students: method

Status: **frozen 26 December 2026**, at commit `c11a9f2`, before anyone produced or looked at a list of colleges by this outcome. Any later change needs a new edition or a published correction.

Two programs written separately from this document, by Claude and by the Codex session, gave the same file. Its SHA-256 is `ef5a4a115201093e5cf6fc2e4c383e4096ee466a71ccec309f852594219cc595`. Rebuild it with `python3 scripts/outcome-pell.py`.

## Question

Among first-time, full-time bachelor's or equivalent degree seekers who received and used a federal Pell Grant during their first year at this institution, what share earned that degree here within 150% of normal program time or by 31 August 2024, whichever came first?

Pell Grants generally support undergraduates with exceptional financial need. Receipt is an imperfect indicator of financial circumstances. Some students with financial need do not receive Pell Grants. Most international students are ineligible.

The Pell group excludes students who entered part-time, transferred in or first received Pell after their first year. Students who transfer out remain in the adjusted cohort unless an allowable exclusion applies. Degrees earned elsewhere do not count.

These figures describe past students. They cannot predict your individual outcome or isolate the college's contribution. Colleges enroll different students.

## A column, not a ranking

Pell graduation is a comparison within the existing graduation edition. The overall graduation rank remains unchanged. There is no separate Pell rank, gap rank or Pell band. Filtering never changes the overall rank.

The overall rate includes Pell students. The two figures are overlapping descriptions of the same cohort and must not be treated as independent evidence of college quality.

- **No Pell rank.** Among the 1,116 colleges with at least 100 Pell students, competition ranks by Pell rate and by overall rate have a correlation of 0.96. Exact Pell ranks are also unstable: of the 1,047 colleges with at least 100 Pell students in both cohorts, the median college would move 48 places from one cohort to the next, and 266 would move 100 or more. In 10-point bands, 446 of the 1,116 would change band.
- **No gap rank.** A small gap can mean that both groups graduate often or that both rarely do. Of the 91 colleges where the two groups are within 2 points and each has at least 100 students, 23 graduate fewer than 40% of their Pell students.
- **Why show it.** At 644 of the 1,116 colleges the Pell rate and the overall rate differ by at least 5 points, and at 218 by at least 10.

## Inputs

| File | Member | SHA-256 of the file named |
|---|---|---|
| `GR2024_PELL_SSL.zip` (2018 cohort, provisional) | `gr2024_pell_ssl.csv` | `b04310ebdd028fd490307ab37d0b7ffd667e2006e73c60759268f171c7a226a7` |
| `GR2023_PELL_SSL.zip` (2017 cohort, revised) | `gr2023_pell_ssl_RV.csv` | `e3a29e7eae0a01eb005e62ee0c6d14fefd565d15a5535924a74ea5c50ee726a7` |
| `data/outcomes/graduation-2024.json`, the frozen graduation file itself | | `43b935a56ad06ab46c7dcc9b692bccea961d709498e586f714d8e995f5395a9a` |

The ZIP files come from `https://nces.ed.gov/ipeds/complete-data-files/`, and the graduation file is at `https://v2.collegefork.com/api/outcomes/graduation-2024`. Hashes cover the ZIP files, not their members. Match member names without regard to case. Read UTF-8 with an optional byte order mark, and match headers in upper case.

## Counts

Keep only the 2,455 colleges of the graduation file, then select `PSGRTYPE` 2. For each group the cohort is `..ADJCT` and the completers are `..CMBAC`, with prefixes `PG` (Pell), `SS` (subsidized loan, no Pell), `NR` (neither) and `TT` (everyone). "Students without a first-year Pell Grant" is `SS` plus `NR`.

For each year, stop the build unless:

- there is at most one record per college, and a college has a record exactly when the graduation file has counts for that cohort
- no count is blank or negative, and completers do not exceed the cohort in any group
- the three groups add up to `TT` for both counts, and `TT` equals the graduation file's counts for that cohort

Check the eight flags obtained by prefixing `X` to each of the four groups' `ADJCT` and `CMBAC` fields. Accept `R`, `Z` and `C`. Treat `J`, `K`, `L`, `N` and `P` as estimates. Stop on any other flag. A `Z` must accompany a zero.

## Status of each college

Apply the first that fits. The previous (2017) cohort has no `small` status.

| Status | Meaning | 2018 cohort | 2017 cohort |
|---|---|---:|---:|
| `unavailable` | no record | 521 | 536 |
| `estimate` | any of the eight flags is an estimate | 1 | 0 |
| `none` | no Pell students in the adjusted cohort | 78 | 83 |
| `small` | fewer than 100 | 739 | |
| `reported` | everything else | 1,116 | 1,836 |

Stop the build unless these counts hold.

## Why 100 students

Absolute change in the Pell rate between the 2017 and 2018 cohorts, in percentage points, from exact fractions and without estimates:

| Pell students in the 2018 cohort | Colleges compared | Median change | Changed 10 points or more |
|---|---:|---:|---:|
| 1 to 29 | 303 | 14.74 | 60.4% |
| 30 to 49 | 82 | 7.04 | 36.6% |
| 50 to 99 | 290 | 6.01 | 29.7% |
| 100 to 299 | 640 | 4.30 | 14.8% |
| 300 to 999 | 353 | 2.66 | 2.0% |
| 1,000 or more | 123 | 1.64 | 0% |

The minimum is a display safeguard, not a statistical guarantee. Pooling two earlier cohorts would have predicted the 2018 rate slightly better than one (a median miss of 2.98 points against 3.23), but a single cohort describes exactly the students behind the overall rate beside it.

Of the 1,447 colleges in the overall ranking, 331 fall below the minimum. That is not a judgment of them.

## Display

On the graduation page, beside the overall rate:

- Show the Pell percentage when the adjusted Pell cohort contains at least 100 students and is not estimated. For smaller groups show counts and "Fewer than 100 Pell students." For zero denominators show "No students in this group" and no percentage. Apply the same size rule independently to the previous cohort and the comparison group. Label estimates explicitly. Keep published counts even when a rate is withheld.
- The comparison group is called "Students without a first-year Pell Grant". Say that it includes students who received Pell later, and that it is not a high-income group. Calculate its rate from the added counts, never by averaging.
- The share of this adjusted first-time, full-time bachelor's-seeking cohort receiving Pell in their first year. It is not the campus-wide Pell share.
- An optional filter for colleges with at least 100 Pell students.
- Percentages rounded like the graduation page's own.

## Output

`data/outcomes/pell-graduation-2024.json`, with the graduation file's exact serialization rules. Keys, in this order: `unitid`, `name`, `state`, `status`, `completers`, `cohort`, `otherCompleters`, `otherCohort`, `previousStatus`, `previousCompleters`, `previousCohort`. Copy `unitid`, `name` and `state` from the graduation file. Keep counts for `small`, `estimate` and `none`. Missing counts are `null`. One record per college, in ascending numeric `unitid` order. The page joins it to the graduation file by `unitid`.

## Release checks

- Someone else's program, written from this document alone, must produce a file with the same SHA-256.
- Publish how many colleges have each status.
