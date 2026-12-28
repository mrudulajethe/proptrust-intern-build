# AI Log

## Tools I used

OpenAI Codex (GPT-6) read the brief, profiled the data, proposed business rules, implemented the application, wrote tests, ran PostgreSQL checks and inspected the local application in a browser. The application itself uses deterministic Python rules.

## Three prompts that mattered

1. Inspect the actual CSV before coding. The analysis found 20 supplied IDs associated with multiple normalized locations. External IDs stayed as evidence.
2. Challenge ten engineering principles and turn them into acceptance criteria. The discussion made conflicting listing dates a review decision and separated affected rows from individual findings.
3. Build and verify each phase. The implementation used a real PostgreSQL test database, synthetic fixtures and a mobile-width browser check.

## Where the AI was wrong

The first design favored the newest listing date without evidence that it was authoritative. The rules review exposed that all 30 candidate groups disagreed on listing date. The implemented rules leave conflicting dates unselected.

The first browser run counted decimal padding and address case conversion as defects. That produced 1,353 initial findings and a 0% score. A clean synthetic regression test now checks that those display changes alone produce no defects. A fresh unconfirmed-date import showed 400 findings across 182 affected rows.

## How I verified the work

Codex checked the seed file hashes against the official repository, ran 28 pytest cases against PostgreSQL and verified 28 passes with one test-client deprecation warning. The browser check covered loading the sample, reviewing a four-source property, viewing clean records at 390 px and reopening history after restarting the application. A later [adversarial review](REVIEW.md) found 16 failing checks on the original commit. After fixes, all 63 tests passed, including a fresh Python process reading an earlier decision. The UI pass added three checks for database-derived totals, decisions and pagination. Desktop and mobile browser checks included a synthetic CSV import, review and download. Deployment preparation brought the suite to 75 passes. A separate loopback smoke check retained the edited R0047 and all 33 exported records after restarting Uvicorn. The [live smoke test](DEPLOYMENT.md#verified-deployment) then verified the same correction and all 33 CSV rows across two Render deployments.

## What I did without AI

The product owner selected Track 3, specified the stack, supplied the ten engineering principles and approved the implementation direction. The candidate should personally verify this account and describe any additional independent work before submission.

## Full history

The full conversation export has not been attached. Include this conversation and any other AI interactions in the submission. This summary is not a transcript.
