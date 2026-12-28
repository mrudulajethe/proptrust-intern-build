# AI Log

## Tools I used

I used OpenAI Codex (GPT-6) for data profiling, design review, implementation, PostgreSQL tests, browser checks, Render deployment and drafting the submission materials, including this log. The application itself uses deterministic Python rules.

## Three prompts that mattered

1. Inspect the actual CSV before coding. The analysis found 20 supplied IDs associated with multiple normalized locations. External IDs stayed as evidence.
2. Challenge ten engineering principles and turn them into acceptance criteria. The discussion made conflicting listing dates a review decision and separated affected rows from individual findings.
3. Build and verify each phase. The implementation used a real PostgreSQL test database, synthetic fixtures and a mobile-width browser check.

## Where the AI was wrong

The first design favored the newest listing date without evidence that it was authoritative. The rules review exposed that all 30 candidate groups had different listing date strings. The implemented rules leave conflicting dates unselected.

The first browser run counted decimal padding and address case conversion as defects. That produced 1,353 initial findings and a 0% score. A clean synthetic regression test now checks that those display changes alone produce no defects. A fresh unconfirmed-date import showed 400 findings across 182 affected rows.

## How I verified the work

Codex matched all four seed files to the official repository and rechecked the 20 reused IDs and 30 groups with differing source date strings. The [adversarial review](REVIEW.md) exposed 16 failing checks before fixes. A [clean-clone run](READINESS.md) passed 75 tests on PostgreSQL with one test-client warning. Browser checks covered desktop and phone widths. On Render, correcting fictional R0047 increased the export from 32 to 33 rows. The [redeploy check](DEPLOYMENT.md#verified-deployment) compared every exported row and verified the audit reason.

## What I did without AI

I chose Track 3, specified the stack and set the rules for what a reviewer could trust. I required the original rows to stay unchanged, apartment numbers to survive matching and unresolved records to stay out of the export. I also asked for expected outcomes before running adversarial tests so we could judge the implementation against those rules.

I wouldn’t let AI decide which source wins a price dispute. Three feeds could repeat the same mistake. On a team, I’d ask AI to surface the disagreement and test the export rules. I’d leave the decision to a reviewer who can cite evidence and record a reason.

## Walkthrough production

Codex used Playwright to capture the live walkthrough and Pillow and FFmpeg to edit it. The first draft used the macOS Reed synthetic voice. I recorded six sections in my own voice for the submission version. Codex used faster-whisper locally to time captions, balanced the audio levels and uploaded the 4:15 video to YouTube as unlisted. [Watch the submission walkthrough](https://youtu.be/nBHYCYFOZLE).

## Full history

Pending attachment of the full Codex conversation, including this review and the walkthrough preparation.
