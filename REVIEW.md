# PropTrust adversarial review

Baseline commit `1af974d`. The expectations below were written before running the adversarial tests. The synthetic [CSV](tests/fixtures/adversarial.csv) reuses X across unrelated listings. Each test selects its own rows. No official property identifiers or market values are used as an oracle.

## Pre-run acceptance matrix

| Case | Input or operation | Expected behavior |
|---|---|---|
| T01 | U1 and U2 | Separate candidates with distinct unit numbers despite equal external IDs and prices. |
| T02 | U1, U0, U2 | No automatic export. A single address choice must never collapse known units 1 and 2 through the unspecified row. |
| T03 | A1 and A2 | Compact St#8 and St Apt 8 identify one unit. There must be only one candidate. |
| T04 | B1 and B2 | A number and unit without a street cannot establish identity. Block unchanged approval and export. |
| T05 | P1 and P2 | Leave price unselected. Refuse unresolved approval. Selecting 330000 retains P2 lineage and both originals. |
| T06 | D1 and D2 | Ambiguous and impossible dates stay blocked without convention confirmation or correction. |
| T07 | N1 and N2 | Invalid grouping and an exponent cannot be silently parsed or approved. |
| T08 | N3 | Preserve 12, warn, require a reason, then allow acknowledgment. |
| T09 | M1 | Three findings, one affected row. Rejection cannot improve quality or permit export. |
| T10 | C1 and C2 | Consolidate once, retain ZIP 02108, exact upload bytes, extra field whitespace and both source rows. |
| T11 | S1 and S2 | One shared edit cannot assign an invented common source to two unknown origins. Separate before independent attribution. |
| T12 | Two different properties | Reject one, move the other to its address, reopen the first. Do not allow duplicate approval on unchanged identity. |
| T13 | Repeated upload | Warn on repeat, allow an explicitly separate batch, preserve prior rejection and independent eligibility. |
| T14 | Quote inside an unquoted address | Reject malformed CSV with no partial rows. |
| T15 | Unterminated quote, wrong width and invalid UTF-8 | Each import fails cleanly with no partial rows. |
| T16 | Valid quoted multiline and doubled quotes | Preserve logical record and exact original extra field. |
| T17 | Fresh Python process after decision | Reload the same workspace through a fresh app lifespan and PostgreSQL pool. Preserve decision, audit and export. |
| T18 | Mixed 19-row batch | Only C1+C2 and A1+A2 qualify initially. Retain all original rows. |
| T19 | Simultaneous identical uploads | Without repeat confirmation, exactly one completed import. |
| T20 | Different city casing on identical unseen address | Boston and BOSTON are equivalent for matching and comparison. |
| T21 | Approved moderate value edited to an extreme | A prior approval must not acknowledge a newly introduced warning sight unseen. Require a fresh review of the warning. |
| T22 | Equipment-like numeric address and city | Reject a city containing only digits. No export without correction. |
| T23 | Empty, duplicate or oversized header | Fail structurally before constructing row mappings. Header fields respect the documented 2,000-character cap. |
| T24 | Approved ordinary record goes stale under newly introduced warning | Export must verify an acknowledgment exists for the actual field value. A generic approved status is insufficient. |
| T25 | Tighten the price bound after a ready import | The newly blocked property appears in review with an explanation, affects current quality and is absent from export. Preserve the original snapshots. |
| T26 | Explicit split of two listing events at one address | Both separated candidates may be approved for distinct events. Preserve their original prices and audit decisions. |
| T27 | Correct a missing source after splitting S1 and S2 | Each corrected label applies only to its own row. |
| T28 | Mixed unit group and missing-origin group in the UI | Explain the required separation before submission. Do not offer a combined approval action. |

## Measured results

The first 30 parameterized checks produced 13 failures and 17 passes before editing application code. After adding T25–T28, I extracted the original application and test configuration from Git commit `1af974d` into a temporary directory and ran all 35 adversarial checks against that copy. **16 failed, 19 passed.** These are test failures, not 16 independent root causes. All 35 passed with the changes, along with the 28 existing tests. The tests used a separate local PostgreSQL database. The old suite was not edited.

### Discrepancies in priority order

| Priority / cases | Actual on the original commit | Fix and verification |
|---|---|---|
| High · T02, T28 | The unknown unit joined known units 1 and 2 into one group. A reviewer could choose unit 1 and consolidate all three. The form offered save and approval. | [workflow.py](app/workflow.py) `split_reason`, `decide`, `recheck` and [detail.html](app/templates/detail.html) require separation when distinct known units coexist. The comparison stays visible. Both combined actions are absent and the backend refuses them. |
| High · T04, T22 | The letters in UNIT satisfied the street check for “80 Unit 4”. Two such rows were automatically merged and exported. A digits-only city also passed. | [rules.py](app/rules.py) `normalize` validates the street independently of its unit and requires a letter in the city. Both cases block unchanged approval and export. This is syntactic validation only. |
| High · T11, T28 | One manual source label applied to both unattributed records and could be approved. | [workflow.py](app/workflow.py) `split_reason` and `decide` require independent attribution. [main.py](app/main.py) `detail` explains the split in the form. T27 verifies subsequent independent edits. |
| High · T12 | A rejected property was reopened after another property moved to its address. The unchanged-key shortcut allowed duplicate approval. | [workflow.py](app/workflow.py) `check_collision` checks other active candidates even on unchanged keys. T26 preserves the documented exception for distinct events explicitly split from the same group. |
| High · T21, T24 | A single edit and approval could acknowledge an unseen $12 warning. Tightening the configured range after approval still exported a value with no matching acknowledgment. | [workflow.py](app/workflow.py) `decide` requires newly introduced warnings to be saved and reviewed. `inventory`, `recheck` and `eligible` compare current warning codes and field values with the latest approval event. The first action is blocked and a saved warning can subsequently be acknowledged. |
| High · T18 | Initial export contained A2 alone, B1+B2 without a street and C1+C2. | With T03 and T04 fixed, the [mixed batch](tests/fixtures/adversarial.csv) retains all 19 rows and exports only A1+A2 and C1+C2. |
| Medium · T25 | After tightening a bound, a ready property failed export but was missing from review. The UI reported zero pending and used stored findings alone. | [main.py](app/main.py) `overview` and `detail` classify live blockers for review. [workflow.py](app/workflow.py) `current_issues` and `snapshot` include live rechecks without modifying historical snapshots. |
| Medium · T19 | Two overlapping submissions without repeat confirmation both completed. They were separate batches. No overwrite was observed. | [ingest.py](app/ingest.py) `ingest` serializes reservation by workspace and checksum using a PostgreSQL transaction advisory lock. A processing or completed match requires repeat confirmation. Only one completed in the concurrent check. |
| Medium · T14, T23 | Strict CSV parsing accepted a bare quote in an unquoted address. A 2,001-character header bypassed the field limit. | [ingest.py](app/ingest.py) `validate_quotes` and `parse` reject both before mapping records. T16 protects valid quoting, commas and embedded newlines. |
| Medium · T03, T20 | Compact unit spelling created two candidates. Case-only differences in an unfamiliar city created a false conflict and zero eligible rows. | [rules.py](app/rules.py) `address`, `comparison`, `conflicts` and [workflow.py](app/workflow.py) `build` and `decide` normalize the terminal hash marker and use the same city comparison for identity, conflict detection and field lineage. Each fixture now produces one eligible candidate. |

### Controls that passed before and after

| Cases | Observed behavior |
|---|---|
| T01, T05 | Explicit apartments remained distinct. Competing prices stayed unselected, approval required selection and the selected price traced to P2. |
| T06–T08 | Both bad dates, malformed thousands grouping and exponential square footage stayed blocked. A confirmed $12 value survived without substitution. |
| T09, T10 | Three missing fields affected one row. Rejection preserved the affected count. The compatible pair retained bytes, ZIP text, raw notes and both links. |
| T13, T15, T16 | Sequential repeats required confirmation and preserved the first rejection. Bad encoding, wrong width and unclosed quotes failed without partial rows. Multiline quoted data survived. |
| T17 | A new interpreter with a fresh FastAPI lifespan and database pool retrieved the earlier price, reason and CSV using the same browser workspace cookie. This did not reboot PostgreSQL or test a hosting redeploy. |
| T23, T26, T27 | Blank and duplicate headers failed. Explicitly separated events retained both prices and the split reason. Separately corrected source names exported against the correct identifiers. |

## Reproduction and residual risks

Follow the [test setup](README.md#tests). Run `python -m pytest -q tests/test_adversarial.py` then `python -m pytest -q`. The tests create synthetic batches in the dedicated test database. The concurrency test intentionally holds the first import inside parsing. No production or seed files are edited.

- A split operates on the whole group. An omitted unit still needs human evidence and reviewers can incorrectly declare separate listing events. There is no postal lookup. The terminal hash convention assumes a unit designator.
- Existing snapshots and grouping decisions are preserved. Live checks can withhold records, but changing identity rules does not automatically regroup earlier imports. Use a confirmed new batch to apply updated matching to old files and review again.
- The repeat reservation is not crash recovery. An abruptly terminated worker can leave a processing row. Operators must inspect it before allowing a repeat.
- Traceability depends on a browser cookie, not a verified person. The process restart check used that cookie. Public deployment, host failover, large-volume concurrency and recovery from storage failure were outside the test.
- One Starlette warning concerns its HTTPX test-client integration. No tests were skipped or marked expected failures.
