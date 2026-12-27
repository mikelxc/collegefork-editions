# Earnings after college: method

Status: **frozen 26 December 2026**, at commit `74fa052`, before anyone produced or looked at a list of colleges by earnings. Any later change needs a new edition or a published correction.

Two programs written separately from this document, by Claude and by the Codex session, gave the same file. Its SHA-256 is `812ea67a08b2f6d98c9f4e06c654a1f38c5d859a5318bcdd8adf828771825ec6`. Rebuild it with `python3 scripts/outcome-earnings.py`.

**Correction, 26 December 2026, before release.** The first version joined by ID alone. That matched West Coast University-Los Angeles to its Texas campus, whose record had taken over its old ID, and left the Texas campus and The Chicago School at Dallas without a result. The section "Changed federal IDs" fixes this. No amount, band or worker count changed. The file before the correction had SHA-256 `5b7eea416fd30d68d5ee8b78cdf6d23b7203d120d431471ed454e99944355195`.

Added 26 December 2026, after the freeze: the section "How steady the bands are" and a note on what the input hashes cover. No rule, input or result changed.

## Question

Among federally aided undergraduates who began at this reporting unit in 2011–12 or 2012–13, what was the median annual earnings amount ten years after estimated entry for those with positive recorded earnings who were not enrolled?

These figures describe 2022 and 2023 earnings in 2024 dollars. They include former students who did and did not finish, across different credentials and majors. They leave out students without federal aid, people classified as enrolled and people without recorded earnings. They are not bachelor's-only outcomes, starting salaries, predictions of your earnings or estimates of what a college adds. Living costs are not adjusted for. Federal privacy protections alter the published figures.

The page must say this wherever the result appears.

## Why there are no rank numbers

Colleges are grouped into earnings bands and listed alphabetically inside each band. A numbered order would claim more precision than the source has:

- The federal documentation says privacy noise moved 14% of the ten-year medians by 1 to 4% and 3% by 5 to 9%. The other 84% moved by less than 1%. The rounded shares total 101%.
- For each banded unit, take S, the middle-half range (P75 minus P25) divided by the square root of the number of workers, and count the other banded units whose medians differ from its own by at most 1.645 × S. With 1,000 or more workers, the median S is $852 and the median count is 100. With 200 to 299 workers, they are $2,702 and 320. This sensitivity check is not a confidence interval and does not cover privacy noise.

Bands do not remove the problem at their edges. Neighboring bands can hold nearly identical earnings, and the page must say so.

## Inputs

| File | SHA-256 of the file named |
|---|---|
| `Most-Recent-Cohorts-Institution_11022026.zip` (the ZIP itself; read its single top-level CSV as UTF-8, allowing a byte order mark) | `4c31be45bb6defc17a972a8084a88d3d7ba4a4044884ea9529c03c7570a7305d` |
| `data/college-fit/institutions.json`, the 2,455 colleges of the 2024 edition | `9f72216a31b4a6542ede2381ae4a40ececd1b962423d99e3e005f8d89a0cb8c9` |

The ZIP comes from `https://ed-public-download.scorecard.network/downloads/`, last updated 2 November 2026. The college list is at `https://v2.collegefork.com/api/college-fit/2024/institutions`. Definitions follow the October 2026 Scorecard documentation.

`NA` means unavailable and `PS` means suppressed for privacy. Map each earnings field on its own: keep published integers, including zero, and encode `NA` and `PS` as `null`. Keep the available fields when another is suppressed, and never infer a missing one. Any other text in a numeric field stops the build.

## Reporting units

The Scorecard gives every campus under one six-digit federal ID (`OPEID6`) the same combined result. Campuses are never treated as separate results.

1. Join our list to the Scorecard by `UNITID`, after the three ID changes below. A duplicate `UNITID` stops the build.
2. Group by `OPEID6`, kept as text. Every Scorecard record with that ID belongs to the unit, including campuses that are not on our list.
3. All records in a unit must agree on `MD_EARN_WNE_P10`, `PCT25_EARN_WNE_P10`, `PCT75_EARN_WNE_P10`, `COUNT_WNE_P10` and `COUNT_NWNE_P10`. Any conflict stops the build.
4. A valid `OPEID6` is exactly six ASCII digits, with leading zeros kept. A college that is not in the Scorecard, or has no valid `OPEID6`, is its own unit and is `unavailable`, with `opeid6` `null` and no other campuses. Missing IDs are never grouped together.
5. Only units with at least one college on our list are published.

### Changed federal IDs

Three campuses on our 2024 list have a new `UNITID` in the Scorecard. One old ID, 443331, now belongs to a different campus.

| Campus on our list | ID on our list | ID in the Scorecard |
|---|---:|---:|
| West Coast University-Los Angeles, North Hollywood, CA | 443331 | 501488 |
| West Coast University-Texas, Richardson, TX | 477039 | 443331 |
| The Chicago School at Dallas, Plano, TX | 492607 | 501549 |

The 2024 and 2025 federal directories give each pair the same name and street address. Look each of these colleges up under its Scorecard ID only, and stop the build unless `INSTNM`, `CITY` and `STABBR` there equal the name, city and state on our list. The output keeps the ID on our list in `colleges`. A Scorecard record matched this way is on our list, so it does not appear in `otherCampuses`.

Centura College-Chesapeake (420024) is not in the Scorecard and stays `unavailable`. A record with the same name and city exists under 232016, but that ID was the Virginia Beach campus until 2024 and has a different street address, so we do not treat them as the same campus.

Campus affiliations are today's and may differ from those when the students attended. A combined result says nothing about one campus.

## Status of each unit

Apply the first that fits:

1. `unavailable`: rule 4 above, or the median is `NA`.
2. `suppressed`: the median is `PS`.
3. `small`: fewer than 200 workers (`COUNT_WNE_P10`). Shown with its figures and no band. A median without a count stops the build.
4. `banded`.

The minimum of 200 is an editorial safeguard, not a guarantee of precision. It leaves 1,739 units.

## Bands

Each band covers $10,000. It includes its lower boundary and excludes its upper one: a median of exactly $60,000 is in the $60,000 band. Use the published amount before any display rounding. The boundaries are an editorial choice. No weights or adjustments.

## Display

- Higher bands first, then alphabetical inside a band. No rank numbers anywhere.
- The median, the number of workers, and the published 25th and 75th percentiles, described as the middle half of individual workers. They show variation among workers, not uncertainty in the median.
- The approximate percentage of non-enrolled former students without recorded earnings: 100 × `COUNT_NWNE_P10` / (`COUNT_NWNE_P10` + `COUNT_WNE_P10`), only when both counts are available and the denominator is above zero. Both counts are privacy-protected. It is not an unemployment rate.
- Every college on our list in the unit, and the number of other Scorecard institutions sharing its `OPEID6` in the 2025–26 file.
- An optional filter for units where every Scorecard record has `PREDDEG` 3, the predominantly bachelor's classification for 2024–25. It is generally based on the largest undergraduate award category and falls back on the institution's classification when awards are unavailable. It covers 1,360 banded units and does not establish which credentials the 2011–2013 entrants pursued.
- A warning when every matched college in the unit has `CURROPER` 0, the federal operating status as of 27 August 2026. Where the status is unknown, say nothing about closure.

Five-year earnings of completers answer a different question. They may become a separate outcome with their own method, and never stand in for this one.

## Output

`data/outcomes/earnings-2026.json`: UTF-8, one JSON array. The first line is `[`, the last is `]`, and each unit is one line between them. Lines are separated by `,` and a newline, and the file ends with a newline. Objects have no spaces between tokens and non-ASCII characters are not escaped. Keys, in this order:

| Key | Value |
|---|---|
| `opeid6` | six-digit text, or `null` for units under rule 4 |
| `status` | as above |
| `band` | lower boundary in dollars as an integer, or `null` unless `banded` |
| `median`, `p25`, `p75` | integers, or `null` |
| `workers`, `withoutEarnings` | integers, or `null` |
| `allBachelors` | `true` when every Scorecard campus in the unit has `PREDDEG` 3, otherwise `false`; `null` when the college is not in the Scorecard |
| `operating` | `true` when any campus on our list has `CURROPER` 1, otherwise `false`; `null` when the college is not in the Scorecard |
| `colleges` | campuses on our list, each `[unitid, name, state]` from our list, sorted by name in Unicode code point order, then `unitid` as an integer |
| `otherCampuses` | campuses not on our list, each `[unitid, name, state]` from the Scorecard (`INSTNM`, `STABBR`), sorted the same way |

`unitid` is an integer. Numbers that are whole in value but written with decimals become integers; a fractional value stops the build. Order: `banded` by band from high to low, then `small`, `suppressed`, `unavailable`. Within each status, and inside each band, sort by the first college's name in code point order, then its `unitid`.

A college matched without a valid `OPEID6` keeps its own `PREDDEG` and `CURROPER` for the two true/false keys.

Keep source text exactly, without normalizing, trimming or changing case. Write each unit as Python's `json.dumps(record, ensure_ascii=False, separators=(",", ":"), allow_nan=False)` does, with the keys in the order above. Do not escape slashes or HTML characters. No byte order mark, LF line endings, and `[]` for an empty list.

Stop the build unless there are exactly 2,236 units holding each of the 2,455 colleges once, with these counts:

| Status | Units | Colleges |
|---|---:|---:|
| `banded` | 1,739 | 1,957 |
| `small` | 230 | 231 |
| `suppressed` | 130 | 130 |
| `unavailable` | 137 | 137 |

## Release checks

- Someone else's program, written from this document alone, must produce a file with the same SHA-256.
- The page publishes the counts above.

## How steady the bands are

Compare each banded unit with the Scorecard's previous ten-year measurement, in calendar years 2020 and 2021, when at least one of its colleges has the same `OPEID6` and a numeric `MD_EARN_WNE_P10` in that file, and all such medians agree. This leaves 1,735 of 1,739 units. Take the median of current divided by historical earnings across those units, keep its full precision, and multiply each historical median by it (about 1.0964). This removes the typical change between the periods, including inflation and other common changes. The percentage change is absolute and relative to the scaled historical median. Historical bands use the scaled amount before rounding. Units are grouped by their current number of workers. Campuses may have joined or left a unit even where its `OPEID6` stayed the same.

The historical file is `MERGED2020_21_PP.csv` in `https://ed-public-download.scorecard.network/downloads/College_Scorecard_Raw_Data_11022026.zip`. The SHA-256 of the uncompressed file is `bdc62e164a71050c6f9b3db22a3f276288bfa13d6f1fd7c88bdde96bb98eff47`.

| Workers | Units | Median absolute percentage change | Changed more than 10% | Same band |
|---|---:|---:|---:|---:|
| 200 to 299 | 91 | 6.3% | 25.3% | 68.1% |
| 300 to 499 | 215 | 3.7% | 13.0% | 72.1% |
| 500 to 999 | 473 | 3.4% | 9.5% | 74.0% |
| 1,000 or more | 956 | 2.2% | 3.3% | 81.8% |
| All | 1,735 | 2.7% | 7.4% | 77.8% |

The changes mix real differences between the two groups of students, privacy noise and small numbers.
