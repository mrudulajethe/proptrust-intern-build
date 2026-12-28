# PropTrust assessment review

**The six Track 3 minimums passed within the tested scope. Submission is incomplete.** The evaluator still needs repository access, full AI history, a completed personal AI reflection, a narrated recording and candidate details.

Reviewed against Manpow revision `984ebcb` using the [README](https://github.com/manpow/intern-build-challenge/blob/984ebcbe1f7c0820e47471693e7533ec2265121b/README.md), [Track 3](https://github.com/manpow/intern-build-challenge/blob/984ebcbe1f7c0820e47471693e7533ec2265121b/tracks/03-messy-property-data.md) and [submission checklist](https://github.com/manpow/intern-build-challenge/blob/984ebcbe1f7c0820e47471693e7533ec2265121b/templates/SUBMISSION.md). Optional ideas and subjective scoring categories carry no pass claims.

## Traceability matrix

| Requirement | Implementation location | Verification method | Actual result | Remaining limitation |
|---|---|---|---|---|
| G1 · Accessible deployment | [Live demo](https://proptrust-demo.onrender.com/), render.yaml | Opened root in browser and queried /health | Pass. Import UI accessible without login and health OK | Free PostgreSQL expires 27 Jan 2027 at 03:50 UTC unless upgraded. Recheck before sending |
| G2 · Complete core flow | app/main.py, scripts/smoke.py | Live HTTP upload, search, detail, approval and CSV download | Pass. Batch 3 changed from 88 pending and 32 ready to 87 and 33 | Synthetic correction only |
| G3 · Refresh and redeploy | app/db.py, [deployment evidence](DEPLOYMENT.md#verified-deployment) | Re-read audit and compare all parsed CSV rows. Checked Render deployment history | Pass. Fresh requests retained R0047 and all 33 rows. Earlier smoke retained them across two deployments | Same workspace cookie required. No additional redeploy during this review |
| G4 · Mobile usability | app/templates, app/static | Browser at 375 × 812, import, overview, queue search, detail and clean list | Pass. Document width 360 px, review controls and export reachable | Emulation only. No physical device or accessibility certification |
| G5 · Core tests | tests/, requirements-dev.txt | Fresh PostgreSQL test database, python -m pytest -q | Pass. 75 passed, one Starlette TestClient deprecation warning | No capacity or concurrency benchmark |
| G6 · Shared source and reproducible README | [Private repository](https://github.com/mrudulajethe/proptrust-intern-build), README.md | Authenticated clone, fresh venv, pip check, database setup, Uvicorn health, GitHub collaborator check | Partial. Setup passed. No non-admin collaborators listed | Grant evaluator read access and verify with their identity. Local check used a socket and port 8048 |
| G7 · One-page AI log and every tool's history | [AI log](AI_LOG.md), [template](https://github.com/manpow/intern-build-challenge/blob/main/templates/AI_LOG.md) | Compared each heading and checked history reference | Incomplete. Tools, three prompts, mistakes and verification present | Candidate must confirm all tools and independent work, explain what they would distrust on a team and attach full histories |
| G8 · One-page decision log | [Decision log](DECISION_LOG.md), [template](https://github.com/manpow/intern-build-challenge/blob/main/templates/DECISION_LOG.md) | Checked all seven sections | Content present. Five choices including product, technical and hosting, assumptions, cuts, failures, cost and ordered next steps | Candidate should confirm wording. Check both logs fit one page in intended format |
| G9 · Narrated 3–5 minute video | Outline below | Checked README and submission materials | Pending. No playable recording supplied | Record with own voice and test viewer permissions |
| T1 · Import messy file in product | app/ingest.py, app/main.py, data/messy-properties.csv | Uploaded supplied CSV to public /import with date confirmation off | Pass. 187 source rows accepted | Public upload requires identical sample bytes. Use local development for unseen synthetic CSVs |
| T2 · Counts by problem before and after | app/workflow.py snapshot, tests/test_manager_ui.py test_dashboard_reconciles | Reconciled persisted findings in tests and checked live totals | Pass. 182 of 187 rows affected. 400 findings less 188 automatic resolutions leaves 212 | A row can have multiple findings. 120 candidates form a separate denominator |
| T3 · Explainable duplicate handling | app/rules.py groups, strong, conflicts and app/workflow.py build | test_exact, test_conflict, unit cases in tests/test_adversarial.py and live group count | Pass. 30 groups. Normalized street, locality and unit guide matching. Strong compatible duplicates consolidate. Conflicts wait for review | No fuzzy matches. Missing unit can require review |
| T4 · Persist approval, rejection and edits | app/workflow.py decide, event and tests/test_flow.py | Live edit and approval, automated reject, reopen, rollback and fresh-process checks | Pass. R0047 missing bedrooms became 3 with reason. Database workflow tests passed | Live redeploy exercised approval. Rejection covered locally. Actor identity is unverified |
| T5 · Export clean records | app/workflow.py eligible, export | Parsed live CSV before and after, ran rejection and invalid-value tests | Pass. R0047 absent from 32-row initial export, present once as approved in 33-row export | Policy eligibility cannot establish real-world truth |
| T6 · Test validation or deduplication | tests/test_rules.py, tests/test_flow.py, [adversarial review](REVIEW.md) | Full suite with independent synthetic fixtures | Pass. Includes invalid numbers, ambiguous dates, ZIPs, distinct units and conflicts | Finite examples cannot cover all feed conventions |
| Track brief · Explain changes and retain evidence | app/db.py, app/workflow.py event, detail view | Inspected original row and audit UI, tested immutability and rollback | Pass. Original values, changes, reason and lineage available | Browser workspace access expires after 30 days |
| Rules · Choose one track, synthetic inputs, preserve seeds | README.md, data/, tests/fixtures | Compared all four data blob hashes with official revision and reviewed synthetic fixtures | Track 3 only. All four matched. Local tests process other inputs | Reviewers must keep free-text fields fictional |
| Rules · Start within seven days, build original work within 24 hours | Git history and candidate timeline | Reviewed commits | Unverified. Commits cannot establish receipt, start, authorship or total effort | Candidate must confirm original work, window with timezone and hours worked. 4–6 hours is expected effort |
| Submission · One message or form | Official checklist linked above | Checked available links and artifacts | Pending. Track, live URL, repo URL and both log files available | Add name, email, resume or LinkedIn, timing, recording and histories. Confirm access before sending |
| Additional check · Credentials | .gitignore, .dockerignore, .env.example, render.yaml, tests/test_deployment.py | Screened Git history for common key, token and secret patterns and inspected DB URL hits | No live credentials identified. Hits were examples or test values. Local .env and PostgreSQL files ignored | Pattern checks are incomplete. Inspect exports and video for secrets and personal data before sharing |

## Evidence boundaries

The clean clone used commit `de63204`, Python 3.12 and PostgreSQL 18. The deployed revision was `b471733`. Only documentation differed. The local check used an isolated PostgreSQL socket and a different HTTP port because 8031 was occupied. Dependency checks passed and /health returned HTTP 200. The current review used fresh HTTP requests in one session for batch 3. The earlier [two-deployment check](DEPLOYMENT.md#verified-deployment) is the evidence for redeployment. Batch URLs are workspace-specific. Start from the public root.

## Four-minute walkthrough outline

Use a fresh browser workspace, the public URL and your own voice. Keep credentials and account settings off screen.

| Time | Show and explain |
|---|---|
| 0:00–0:30 | Introduce the analyst receiving five feeds. Explain how conflicting prices could reach a downstream team and why the analyst needs the original evidence. |
| 0:30–1:05 | Load the sample with date confirmation off. Point to 182 affected rows out of 187, then 188 automatic resolutions out of 400 findings. Show one problem type before and after. Explain how grouping leaves 120 candidates, including 88 pending. |
| 1:05–1:45 | Search for 2765 Walnut. Show three prices of $147,000 and one of $1,200, plus different dates. Explain the choice to preserve alternatives and leave this group pending. Explain why fuzzy matching was cut given the risk of merging separate homes. |
| 1:45–2:45 | Clear search, find R0047 and show the empty bedroom field. State that 3 is a fictional test correction. Enter it and a reason, approve, refresh, then show the unchanged source and audit entry. |
| 2:45–3:15 | Show 87 pending and 33 ready. Download the clean CSV and locate approved R0047. Explain why the unresolved Walnut group stays out. |
| 3:15–3:45 | Explain how a 0% initial score prompted investigation. Decimal padding and address capitalization were inflating defect counts. Show test_clean_score and explain the correction. |
| 3:45–4:00 | Describe the next priority, authenticated reviewer ownership, and why a browser cookie cannot establish who approved a change. |
