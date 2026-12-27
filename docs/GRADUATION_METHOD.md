# Six-year graduation ranking: method

Status: **frozen 26 December 2026**, at commit `2271160`, before anyone produced or looked at the ordered list. Any later change needs a new edition or a published correction.

Two programs written separately from this document, by Claude and by the Codex session, gave the same file. Its SHA-256 is `43b935a56ad06ab46c7dcc9b692bccea961d709498e586f714d8e995f5395a9a`. It has 1,447 ranked colleges, 486 too small to rank, 1 estimate and 521 without a published rate. Rebuild it with `python3 scripts/outcome-graduation.py`.

Clarified 26 December 2026, after the freeze: the "Edition" section now says which institutions are on the list and where to download it. No rule, input or result changed.

## Question

Among first-time, full-time students who entered seeking a bachelor's or equivalent degree, what share earned one at the same institution within the IPEDS completion window, usually six years?

This describes a past entering cohort. It does not estimate your individual probability of graduating or isolate the college's contribution. Colleges admit different students, and nothing here adjusts for that. Students who transfer out remain in the adjusted cohort unless an allowable exclusion applies. Degrees earned elsewhere do not count as completions here.

The page must say this wherever the ranking appears.

## Edition

This is the **2024 graduation edition**, covering the IPEDS 2018 entering cohort. Completion is measured by 150% of normal program time or 31 August 2024, whichever came first. Full-year reporting institutions may include entrants through 31 August 2019.

The colleges are the 2,455 in our 2024 edition: active four-year degree-granting institutions in the 50 states and DC that report offering a bachelor's degree (IPEDS `HD2024` `CYACTIVE` 1, `ICLEVEL` 1, `DEGGRANT` 1, and `IC2024` `LEVEL5` 1). The exact file, with the hash below, is at `https://v2.collegefork.com/api/college-fit/2024/institutions`. It includes system offices and institutions without first-time students, which have no rate. The 2025 directory may link here with the label "2024 graduation results · 2018 entering cohort". It gets no graduation rank of its own, because it reuses the same observations.

## Inputs

| File | Member | SHA-256 |
|---|---|---|
| `GR2024.zip` | `gr2024.csv` | `7cd2cc6bf10920c4f2eded5e7f8887602f11e84abddba3aa5267334d6c69c205` |
| `DRVGR2024.zip` | `drvgr2024.csv` | `a76510be4a973d85f9201c8ea0bb5a1211c1143ea54ca971d5aec80e412355a8` |
| `GR2023.zip` | `gr2023_RV.csv` | `59b69f36561aec769695cd5bad9478c53084641c2df36835f13e78c6bd28b6ea` |
| `DRVGR2023.zip` | `drvgr2023_RV.csv` | `34c598b252e9fb0119acb863e465698bee8484f2e74ac09d26d8379edc045360` |
| `data/college-fit/institutions.json` | names, states and the list of colleges | `9f72216a31b4a6542ede2381ae4a40ececd1b962423d99e3e005f8d89a0cb8c9` |

The ZIP files come from `https://nces.ed.gov/ipeds/complete-data-files/`. The 2023 files are the revised ones and give the previous (2017) cohort.

## Counts

Use `GRTOTLT` for `SECTION` 2 and `COHORT` 2. The cohort is `GRTYPE` 8 and the completers are `GRTYPE` 12.

Stop the build unless all of these hold, in both years, for every college that has a cohort row:

- one row per `UNITID` and `GRTYPE`, with no blank or negative count and a cohort above zero
- types 9 + 16 + 43 + 44 equal type 8
- types 10 + 11 + 12 equal type 9
- types 13 + 14 + 15 equal type 12
- completers do not exceed the cohort
- the rate, rounded to a whole percent with halves up, equals `GBA6RTT`

An absent component row may count as zero only inside these checks. An absent type 12 row means zero completers only when they all pass and `GBA6RTT` is explicitly 0. A blank count or an unavailable rate is never turned into zero.

## Status of each college

Apply the first that fits:

1. `unavailable`: no cohort row and no published rate. A published rate without a cohort row stops the build.
2. `estimate`: the type 8 or type 12 row has a flag (`XGRTOTLT`) other than `R`. Shown as "IPEDS estimate — unranked".
3. `small`: fewer than 100 students in the cohort. Shown with counts and rate as "Fewer than 100 students — unranked".
4. `ranked`.

The previous cohort gets `unavailable`, `estimate` or `reported` by the same tests, without a size limit.

## Ranking

1. The rate is completers divided by cohort, kept as an exact fraction.
2. Higher rates rank first. Equal fractions share a rank, and the following ranks skip (1, 2, 2, 4).
3. Ties are listed alphabetically. There are no weights, adjustments, reputation scores or manual changes.

## Display

Show the entering year, the rate, completers, cohort size, and the previous cohort's rate and counts, or "Previous cohort unavailable". Explain that ranks use exact fractions and displayed rates are rounded. Where different rates look the same, say so. State that small differences in rank may reflect very small differences in past outcomes.

## Output

`data/outcomes/graduation-2024.json`: UTF-8, one JSON array. The first line is `[`, the last is `]`, and each college is one line between them. Lines are separated by `,` and a newline, and the file ends with a newline. Objects have no spaces between tokens and non-ASCII characters are not escaped. Keys appear in this order:

`unitid`, `name`, `state`, `status`, `rank`, `completers`, `cohort`, `previousStatus`, `previousCompleters`, `previousCohort`

Values that do not exist are `null`. Counts are kept for `small` and `estimate`. Order: ranked colleges by rank, then `small`, `estimate` and `unavailable`. Within a rank or status, sort by name in Unicode code point order, then by `unitid`.

## Release checks

- Someone else's program, written from this document alone, must produce a file with the same SHA-256.
- Publish how many colleges have each status.

## Why 100 students

Absolute change in rate between the 2017 and 2018 cohorts, in percentage points, without the one estimated college. The Codex session calculated these. No college names were looked at.

| 2018 cohort | Colleges | Median change | Changed 10 points or more |
|---|---:|---:|---:|
| 50 to 99 | 92 | 6.65 | 31.5% |
| 100 to 299 | 397 | 3.91 | 12.3% |
| 300 to 999 | 611 | 2.50 | 1.8% |
| 1,000 or more | 438 | 1.26 | 0% |

At 100 students, one more graduate moves the rate by at most one point. The minimum is an editorial safeguard against noise, not a statistical guarantee. It leaves 1,447 colleges to rank.

Pooling two cohorts was tested and rejected. Across 1,527 colleges, the 2017 cohort alone missed the 2018 rate by a median of 2.35 points, and 2016 and 2017 together missed it by 2.34.
