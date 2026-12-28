# PropTrust

A property operations analyst can compare conflicting listings, trace decisions to the original feeds and download only records that pass a documented policy.

**Track 3 — Messy Property Data** · [Challenge](https://github.com/manpow/intern-build-challenge/blob/main/tracks/03-messy-property-data.md)  
**[Open the live PropTrust demo](https://proptrust-demo.onrender.com/)** · [Deployment evidence](DEPLOYMENT.md#verified-deployment) · [Assessment matrix and video outline](READINESS.md) · **[Watch the narrated walkthrough](https://youtu.be/nBHYCYFOZLE)** (4:15).

Choose **Load sample dataset**. Use synthetic inputs only. Render reports that the free database expires on January 27, 2027 at 03:50 UTC unless upgraded.

## Manpow submission

| Item | Details |
|---|---|
| Candidate | Mrudula. Full name, email, and résumé or LinkedIn are pending candidate confirmation. |
| Track | Track 3 — Messy Property Data |
| Deployed application | [PropTrust](https://proptrust-demo.onrender.com/). No demo login required. Choose **Load sample dataset**. |
| Source repository | [mrudulajethe/proptrust-intern-build](https://github.com/mrudulajethe/proptrust-intern-build) |
| Video walkthrough | [Unlisted YouTube walkthrough](https://youtu.be/nBHYCYFOZLE), 4:15, narrated by the candidate |
| AI interaction history | [Codex conversation transcript](AI_TRANSCRIPT.md) |
| Project logs | [AI log](AI_LOG.md) and [decision log](DECISION_LOG.md) |
| 24-hour assessment window | Start, end, and timezone are pending candidate confirmation. The first recorded challenge prompt was December 27, 2026 at 8:38 p.m. CST (UTC−06:00). |
| Actual focused work | Pending candidate confirmation. Conversation timestamps do not measure active work. |

## The problem

The same address arrives with different prices, incomplete physical attributes and dates in several formats. An analyst needs to see what the application changed, what remains uncertain and which rows support a decision. Trust here means compliance with the export rules. An approved listing may still be wrong in the real world.

## What I built

1. Open the home page and choose **Load sample dataset** or **Upload CSV**. Leave date confirmation unchecked unless you know the feed's date convention.
2. Inspect **Import overview**. Compare before, after automatic processing and current findings, then check which sources contribute defects.
3. In **Review queue**, filter by conflict or search for 2765 Walnut. Compare original records, inspect normalized values, and select source values or type corrections. Supply a reason. Save holds the record for review. Approval accepts remaining warnings and confirms the displayed identity. Use **Keep all separate** if the grouping is wrong. This returns the source rows to review as individual candidates.
4. Open **Clean records** to search, inspect lineage and download the full eligible batch. The search narrows the table only. Rejected records can be reopened from the report. Export never includes pending, rejected or superseded records.
5. Revisit the import from the same browser. The opaque workspace cookie lasts 30 days. Clearing it loses access through the UI. Use synthetic data only.

## Key decisions

Reviewed decisions are in [DECISION_LOG.md](DECISION_LOG.md). Separate immutable evidence from canonical values, use conservative identity matching, and give a reviewer the final decision on conflicting assertions.

## Architecture

One Python 3.12 FastAPI process serves Jinja2 templates, CSS, small JavaScript controls and form routes. Pydantic checks decision metadata. The standard CSV parser feeds pure Python rules. SQLAlchemy 2 and Psycopg persist all batches in PostgreSQL. There is no runtime AI dependency.

- `app/db.py` creates seven tables at startup under an advisory lock. PostgreSQL triggers block changes to raw rows, audit events and original upload fields. Initialization is repeatable on the current schema. Future schema changes need explicit migrations.
- `app/ingest.py` retains the uploaded bytes, SHA-256, date preference, rules version and source strings. A second transaction persists the batch's raw rows and processed results together. A failed transaction leaves failure metadata. Matching and exports are batch-scoped.
- `app/rules.py` handles representation, types, dates, identity and plausibility.
- `app/workflow.py` links raw rows to candidate snapshots, individual findings and affected rows. JSONB stores canonical strings or nulls, with Decimal and date conversion for validation. Each event references its batch, source IDs, actor, timestamp, action, prior and resulting state and reason. A review transaction locks the import and checks the property version before writing.
- `app/main.py` serves the UI and CSV using the same eligibility function. Only ready or approved active candidates with sources, valid fields and no open decisions qualify. Formula-like text is escaped. Import ZIP columns as text in spreadsheet programs to retain leading zeros.

## Running locally

Use Python 3.12 and a running PostgreSQL 14+ server with permission to create databases and table triggers. With repository access and a local PostgreSQL role that can authenticate over localhost, run these commands on macOS or Linux. Skip the first two lines if already in the repository root.

```sh
git clone https://github.com/mrudulajethe/proptrust-intern-build.git
cd proptrust-intern-build
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
createdb proptrust
createdb proptrust_test
cp -n .env.example .env
```

Set the URLs in your private `.env` if your host, role, port or authentication differs. Existing environment variables take precedence. Start the server.

```sh
uvicorn app.main:app --host 127.0.0.1 --port 8031
```

Open [PropTrust](http://127.0.0.1:8031/) and [database health](http://127.0.0.1:8031/health). The health route queries the imports table.

| Variable | Meaning |
|---|---|
| DATABASE_URL | Required PostgreSQL connection URL. The app accepts postgresql or postgresql+psycopg schemes. |
| TEST_DATABASE_URL | Dedicated test database URL ending in a database name with the suffix _test. Use a different name from the application database. |
| MAX_BYTES | File limit, default 5,242,880 bytes |
| MAX_ROWS | Default 5,000 rows |
| SECURE_COOKIE | Set to true on HTTPS and false for local HTTP |
| PORT | Deployment port for the container entrypoint |

## CSV contract

Use UTF-8 with optional BOM and comma delimiters. Header names are trimmed and lowercased. Required headers are `address,city,state,list_price,sqft,property_type,source`. See [data/README.md](data/README.md) for all seed fields. Absent optional columns are treated as missing values. Extra columns survive in raw evidence. Reject duplicate or blank headers, inconsistent row widths, empty data, invalid quoting detected by strict CSV parsing, binary NULs, more than 100 columns or fields over 2,000 characters. A repeated completed file needs explicit confirmation. The input files were taken unchanged from [Manpow's pinned dataset](https://github.com/manpow/intern-build-challenge/tree/984ebcbe1f7c0820e47471693e7533ec2265121b/data).

## Data rules, version 1.2

**Hard requirements.** Address, city, recognized US state or DC, property type, positive price, positive integer square footage and a source are required. Unknown categories require acknowledgment. Nonempty ZIPs must be five digits or ZIP+4. Prices and estimates use USD. Numbers must match the supported decimal grammar with up to two decimal places and magnitude below 10^18. Integer fields cannot have nonzero fractions. Beds, baths, days listed and estimates cannot be negative. Lot area and year must be positive when supplied. A malformed optional value must be corrected or explicitly cleared. Missing ZIP, beds, baths, status or listing date warns. Other absent estimates and optional attributes may stay null.

**Configurable assumptions.** Edit BOUNDS and year limits in app/rules.py and increment the rule version when changing the policy. Warn outside $10,000–$2,000,000, 300–10,000 square feet, 0–15 beds or baths, and 1800 through the import year plus one. Bounds are inclusive. A reviewer can acknowledge plausible extremes with a reason. Save a change that introduces a warning before approving it. Export checks the latest acknowledgment for that warning and value. No statistical substitution or geographic ZIP inference occurs.

**Normalization.** Trim and collapse whitespace, use known city casing and explicit Ft Worth and Kansas Cty aliases, normalize known categories, state codes, street suffixes and unit markers. Preserve raw source labels. Parse currency, grouped digits and sqft only when the complete syntax matches. Year-first YYYY-MM-DD and YYYY/MM/DD are accepted. Year-last dashes mean day first and slashes month first. When swapping month and day would yield a different valid date, require explicit import confirmation or a reviewer-supplied ISO date. Invalid dates are never rescued by switching conventions.

**Identity.** A unit label alone cannot supply the street name, and a city needs at least one letter. Compact terminal #8 and Apt 8 are treated alike. Groups spanning known distinct units or multiple unknown sources must be split before approval. Use normalized street including number, direction and unit, city and state. External IDs and price never establish a match. Different explicit units stay separate. A missing unit among known units raises a group for review. Require one agreed valid ZIP base for automation. Distinct full ZIP strings, including ZIP+4 differences, receive conservative conflict review. Unanimous compatible values can fill missing fields with provenance. Disagreeing nonempty assertions, including dates and estimates, stay unselected. No source wins automatically. A reviewer may consolidate, split the whole group, or reject it. To reject individual members, separate first. A change colliding with another candidate is blocked pending a corrected import.

## Metrics

- Input quality is 100 times (original row count minus distinct rows with open findings or rejection) divided by original row count. A rejected row remains affected. Acknowledgments resolve workflow concerns. Initial and automatic snapshots are retained. Current results reflect decisions.
- Findings count individual problems. One group-level duplicate finding may affect many rows. A row may have several findings. The baseline includes actionable formatting differences and uses normalized comparison keys to detect duplicates. Ordinary decimal scale and case-only address rendering are audited without counting as defects.
- Automatic resolution rate uses the reduction in original findings divided by original findings. The pipeline discovers findings in one pass. With no original findings there is no rate.
- Export readiness counts eligible candidates over active property candidates including rejections, excluding superseded groups. Splitting changes this denominator. Queue counts are candidates, not findings.
- Source pass rate uses input rows from that label without attributable format or validation defects divided by all its input rows. Cross-source disputes do not establish fault.

## Tests

Activate the virtual environment and configure TEST_DATABASE_URL as above. Run `python -m pytest -q`. Tests use real PostgreSQL and insert synthetic batches with separate owners. Use a disposable database. No production database should be used. Tests cover unit parsing, ambiguity, matching, review, audit rollback, immutability, isolation, CSV eligibility and seed regression. The browser sample with date confirmation **off** yielded 187 source rows, 120 candidates, 30 duplicate groups, 32 ready and 88 pending. Those results are regression observations, not UI constants.

See the [adversarial review](REVIEW.md) for the 19-row fixture, original failures, fixes and regression results.

## Deployment

The [Render Blueprint](render.yaml) defines a Docker web service and private managed PostgreSQL database. Follow the [deployment runbook](DEPLOYMENT.md) for build and startup commands, environment configuration, baseline schema safety, access limitations and the restart smoke test. The public configuration accepts only the supplied synthetic CSV. Local development retains general CSV import. Render built the Docker image and served the demo successfully across two deployments.

## AI usage

See [AI_LOG.md](AI_LOG.md). The [AI interaction transcript](AI_TRANSCRIPT.md) contains this project’s Codex conversation through submission preparation.

## Known limitations

This demo uses browser workspaces without authenticated user identity, retention controls or rate limiting. CSV processing is synchronous and the report loads a batch in memory. Large files or many simultaneous users need load testing, bulk inserts, database-side pagination and resource controls. Matching is intentionally narrow. It cannot verify addresses externally, infer omitted apartments, partially split a group into user-defined subgroups, or reconstruct listing history. Interrupted workers can leave a processing entry requiring operator inspection. Future work includes authenticated review ownership, additional address fixtures and a guided partial-merge flow.
