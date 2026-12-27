# CollegeFork editions

The data, methods, programs and federal source files behind the outcome pages on [CollegeFork](https://v2.collegefork.com/#/graduation). Anyone can rebuild a result, challenge it or propose a correction.

| Outcome | Method | Data |
|---|---|---|
| Six-year graduation, ranked | [method](docs/GRADUATION_METHOD.md) | [data](data/outcomes/graduation-2024.json) |
| Graduation of Pell Grant students, not ranked | [method](docs/PELL_GRADUATION_METHOD.md) | [data](data/outcomes/pell-graduation-2024.json) |
| Earnings ten years after entry, in $10,000 bands | [method](docs/EARNINGS_METHOD.md) | [data](data/outcomes/earnings-2026.json) |
| Federal borrowing, alphabetical | [method](docs/DEBT_METHOD.md) | [data](data/outcomes/debt-2026.json) |

There is no overall "best colleges" list. How much each outcome matters is the applicant's decision.

- **Rebuild:** [EDITIONS.md](EDITIONS.md) has the commands and the expected hashes. `SHA256SUMS` lists every data and source file.
- **Challenge:** open an issue naming the edition, the college and a public source. Issues are public at once, so leave out personal information and student records.
- **Correct:** open a pull request. A correction adds a new revision and never replaces a published file.

Programs are under the [MIT license](LICENSE). Methods and our compiled data are under [CC BY 4.0](LICENSE-DATA.md). Federal source files keep their own terms.
