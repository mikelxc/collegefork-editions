# Trial correction

**This is an exercise. The borrowing file here has a known mistake. It never appeared on the CollegeFork site.**

It is an early version of the borrowing file. Three campuses on our 2024 list have a different federal ID in the 2025-26 records, and one old ID now belongs to another campus. This version looks colleges up by the old IDs.

1. Rebuild the wrong file from the top folder: `python3 exercise/scripts/outcome-debt.py --source-dir inputs --output wrong.json`. Its SHA-256 should be `18d809a9c6c2ae3b0eef576aaba1cd2533ba7124fcf3b2b3e82cd3c9a1b384f7`.
2. Find the three campuses and correct a copy of the program. The [method](../docs/DEBT_METHOD.md) gives the rules.
3. A correct file has the SHA-256 `a1c423883056fc0dce521676c00954628e1a62f8470794c85c04170bcba375e2`.
4. Open a pull request that adds your program and findings in a new folder. Leave the files here unchanged.
