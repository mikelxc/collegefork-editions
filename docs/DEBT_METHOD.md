# Federal borrowing among completers: method

Status: **frozen 26 December 2026**, at commit `bf3af4e`, before anyone produced or looked at a list of colleges by debt. Any later change needs a new edition or a published correction.

Two programs written separately from this document, by Claude and by the Codex session, gave the same file. Its SHA-256 is `a1c423883056fc0dce521676c00954628e1a62f8470794c85c04170bcba375e2`. Rebuild it with `python3 scripts/outcome-debt.py`.

**Correction, 26 December 2026, before release.** The first version joined by ID alone, so it showed the Texas campus's loan rate under West Coast University-Los Angeles and left the Texas campus and The Chicago School at Dallas without a result. The earnings method's section "Changed federal IDs" now applies here too, and each college's loan rate comes from its Scorecard ID. No median or borrower count changed. The file before the correction had SHA-256 `18d809a9c6c2ae3b0eef576aaba1cd2533ba7124fcf3b2b3e82cd3c9a1b384f7`.

## Question

Among undergraduate federal student loan borrowers who separated from this reporting unit during federal fiscal years 2024 and 2025 and were classified by the Department of Education as completers, what was the median cumulative amount they borrowed for undergraduate study at this unit?

The federal completion classification can include someone who completed an earlier credential before withdrawing, or who later received a graduate-level loan. It does not necessarily mean the student graduated when they left.

The period runs from 1 October 2023 to 30 September 2025. These are separation dates, not the dates of every loan. The amount includes undergraduate federal student loans disbursed at this unit through separation, adjusted for refunds recorded when the data were extracted. It excludes Parent PLUS loans, Perkins loans, private loans, graduate borrowing and loans at other units. It measures cumulative borrowing, not the outstanding balance or future repayment cost. Borrowers who took no qualifying loan are outside the calculation. Amounts are published in dollars as reported, without an inflation adjustment by CollegeFork.

## A lookup, not a ranking

This outcome has no ranks, no bands and no sorting by amount. A lower median among borrowers can go with higher costs, larger family contributions or more private borrowing, so an order would suggest a conclusion the data cannot support. Many units also share the same median: 108 publish exactly $27,000. Federal borrowing limits may contribute to that, but these data cannot establish why.

The page must show this beside the results:

> A smaller amount does not necessarily mean a college costs less. These figures exclude students who did not borrow and cannot show how much families paid from savings, income, private loans or other sources. Program length, transfer history and federal loan limits also affect the result. This is neither a total price nor a prediction of your borrowing.

## Inputs and reporting units

The two inputs, their hashes, the missing-value rules, reporting-unit rules 1 to 5 with the changed federal IDs, and the text and number rules are those of the [earnings method](EARNINGS_METHOD.md), with these fields in place of the earnings ones:

| Field | Meaning |
|---|---|
| `GRAD_DEBT_MDN_SUPP` | the median above, as shown to consumers: suppressed below 30 borrowers |
| `GRAD_DEBT_N` | the number of borrowers behind it |
| `PLUS_DEBT_INST_COMP_MD_SUPP` | median Parent PLUS borrowing at this unit for completing students associated with Parent PLUS loans, suppressed below 30 |
| `PLUS_DEBT_INST_COMP_N` | the number of students associated with those loans |
| `PCTFLOAN` | the share of a campus's undergraduates receiving a federal student loan in 2024–25 |

The first four must agree across every record in a unit. `PCTFLOAN` belongs to one campus. It is never averaged, compared across a unit or required to agree.

The raw `GRAD_DEBT_MDN` is not used. It would add 33 medians based on fewer than 30 borrowers.

## Status of each unit

Apply the first that fits:

1. `unavailable`: rule 4 of the reporting units, or `GRAD_DEBT_MDN_SUPP` is `NA`.
2. `suppressed`: `GRAD_DEBT_MDN_SUPP` is `PS`.
3. `published`. A median without a count, or with a count below 30, stops the build.

## Display

- Alphabetical by the unit's first college. Search by name, filter by location, and the same optional `PREDDEG` 3 filter as earnings, with the same explanation. No sorting by amount and no colors that suggest good or bad.
- The median and the number of borrowers. Units with 30 to 99 borrowers say "Small group".
- Every college on our list in the unit, each with its own `PCTFLOAN`, labelled: "Undergraduates receiving a federal student loan, 2024–25. This campus's annual borrowing rate covers all undergraduates. It does not measure the percentage of completers who borrowed during their entire education." A true zero is shown as 0%, and a missing rate as not available.
- The shared-campus disclosure and the operating warning, as for earnings.
- Parent PLUS figures only in a separate section that starts closed, with their own count and dates: students who separated between 1 July 2023 and 30 June 2025. Say: "Median Parent PLUS borrowing at this reporting unit for completing students associated with Parent PLUS loans. The count represents students associated with these loans. This is a separate borrowing population and cannot be added to the student median to estimate family debt."
- Units without a median stay searchable, with the reason.

## Output

`data/outcomes/debt-2026.json`, written exactly like the earnings file: the same line layout, `json.dumps` settings and text rules. Keys, in this order:

| Key | Value |
|---|---|
| `opeid6` | as for earnings |
| `status` | as above |
| `median`, `borrowers` | integers, or `null` |
| `parentMedian`, `parentStudents` | integers, or `null` |
| `allBachelors`, `operating` | as for earnings |
| `colleges` | campuses on our list, each `[unitid, name, state, rate]`, sorted as for earnings. `rate` is `PCTFLOAN` in hundredths of a percent as an integer (`0.4567` is `4567`), or `null` |
| `otherCampuses` | as for earnings |

`PCTFLOAN` has at most four decimals and lies between 0 and 1; anything else stops the build. A matched college without a valid `OPEID6` keeps its own rate, and its four unit figures are `null`.

Order: every unit by its first college's name in code point order, then its `unitid`, whatever its status.

Stop the build unless there are exactly 2,236 units holding each of the 2,455 colleges once, with these counts:

| Status | Units | Colleges |
|---|---:|---:|
| `published` | 1,824 | 2,043 |
| `suppressed` | 153 | 153 |
| `unavailable` | 259 | 259 |

## Release checks

- Someone else's program, written from this document alone, must produce a file with the same SHA-256.
- The page publishes the counts above.
