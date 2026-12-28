# PropTrust AI interaction transcript

Manpow Software Development Intern Build Challenge · Track 3 — Messy Property Data

This export contains the candidate’s prompts and Codex’s visible updates and replies in chronological order, through preparation of the submission. It omits tool calls and raw tool output, system and app metadata, and attachment bytes. Local paths, personal and superseded video links, and account dashboard links were redacted.

## Candidate · 2026-12-28 02:38:22 UTC

```text
I am completing the Manpow Software Development Intern
Build Challenge.

Official challenge repository:
https://github.com/manpow/intern-build-challenge

I have selected Track 3: Messy Property Data.

Act as my AI software engineering partner. I will act as
the product owner and technical decision-maker.

Our objective is to design, implement, test, and deploy a
functional property data quality platform called PropTrust.

This is a time-constrained assessment with an expected
working effort of 4–6 hours. Prioritize business value,
correctness, explainability, maintainability, and successful
deployment over unnecessary technical complexity.

Before writing any code:

1. Read the official README, Track 3 specification, supplied
   datasets, and submission templates.

2. Inspect messy-properties.csv programmatically. Report
   its actual schema, source names, record count, missing
   values, formatting inconsistencies, suspected duplicates,
   numeric outliers, and date formats.

3. Separate mandatory requirements from optional features.

4. Propose a minimal architecture satisfying every mandatory
   requirement using Python, FastAPI, PostgreSQL, SQLAlchemy,
   server-rendered HTML, and pytest.

5. Identify ambiguous business requirements and recommend
   explicit assumptions, including:
   - What constitutes a valid record?
   - When are two properties duplicates?
   - Which corrections can be automated?
   - When should a human resolve conflicting values?
   - What data qualifies for export?
   - How will data quality be measured?

6. Propose a database schema and explain how we will preserve
   raw data, source provenance, and auditability.

7. Compare at least two approaches to duplicate detection,
   including the risk of false-positive merges.

8. Produce a prioritized implementation plan that fits the
   assessment timeline.

Do not modify the repository yet. Stop after presenting
the proposed design so I can review and approve the
technical decisions.

Do not fabricate dataset findings. Distinguish observed
facts, assumptions, and recommendations.
```

---

## Codex progress update · 2026-12-28 02:38:26 UTC

I’ll check the official materials and profile the CSV read-only, then separate the findings from the design decisions for your review.

---

## Codex progress update · 2026-12-28 02:39:26 UTC

I verified 187 rows and five source labels. The CSV has 91 distinct property IDs, and the data guide warns that those IDs are unreliable. I’ll compare them with normalized addresses and check which conflicts a reviewer would actually see.

---

## Codex response · 2026-12-28 02:43:40 UTC

# PropTrust — Technical Design Proposal

**Manpow Software Development Intern Build Challenge**
**Track 3 — Messy Property Data**
**Status — Awaiting product owner approval**

I reviewed the official challenge materials and programmatically analyzed the supplied CSV. The repository remains untouched. No application code has been written.

My recommendation is to build PropTrust as a **property data cleaning and human review platform** that turns unreliable property records into an explainable, exportable dataset.

The most important product principle is that **PropTrust should never silently turn uncertain information into trusted information.**

---

## 1. Official challenge analysis

### Materials reviewed

I inspected the official repository at commit `984ebcbe1f7c0820e47471693e7533ec2265121b`.

| Material | Purpose | Status |
|---|---|---|
| [Official README](https://github.com/manpow/intern-build-challenge/blob/main/README.md) | Rules, evaluation and submission | Reviewed |
| [Track 3 specification](https://github.com/manpow/intern-build-challenge/blob/main/tracks/03-messy-property-data.md) | Product requirements | Reviewed |
| [Dataset documentation](https://github.com/manpow/intern-build-challenge/blob/main/data/README.md) | Field definitions and limitations | Reviewed |
| [messy-properties.csv](https://github.com/manpow/intern-build-challenge/blob/main/data/messy-properties.csv) | Primary input dataset | Programmatically analyzed |
| [properties.csv](https://github.com/manpow/intern-build-challenge/blob/main/data/properties.csv) | Clean reference dataset | Inspected |
| [properties.json](https://github.com/manpow/intern-build-challenge/blob/main/data/properties.json) | Clean reference in JSON | Inspected |
| [AI log template](https://github.com/manpow/intern-build-challenge/blob/main/templates/AI_LOG.md) | AI usage documentation | Reviewed |
| [Decision log template](https://github.com/manpow/intern-build-challenge/blob/main/templates/DECISION_LOG.md) | Engineering decisions | Reviewed |
| [README template](https://github.com/manpow/intern-build-challenge/blob/main/templates/README_TEMPLATE.md) | Project documentation | Reviewed |
| [Submission checklist](https://github.com/manpow/intern-build-challenge/blob/main/templates/SUBMISSION.md) | Final deliverables | Reviewed |

### Evaluation criteria

The [official scoring rubric](https://github.com/manpow/intern-build-challenge#what-we-are-looking-for) should directly influence our priorities.

| Category | Points | PropTrust strategy |
|---|---:|---|
| Concept grasp | 25 | Explainable validation, deduplication and conflict resolution |
| AI creativity and verification | 25 | Dataset investigation, adversarial testing, documented corrections |
| Independence and shipping | 20 | Early deployment, persistent database, production verification |
| Product judgment | 15 | One intuitive, complete workflow |
| Code quality | 15 | Small modules, deterministic rules, meaningful tests |
| **Total** | **100** | |

An important observation is that 50% of the assessment concerns conceptual understanding and AI usage. We should invest meaningful time in verifying our decisions and documenting our reasoning.

### Challenge constraints

- Complete the assessment within the official 24-hour window.
- Target 4–6 focused working hours.
- Use synthetic data.
- Provide a functioning deployed application.
- Support previously unseen compatible data.
- Preserve AI interaction history.
- Build the solution during the assessment window.

The evaluators may supply a different dataset. Hardcoding corrections for particular record IDs or addresses would undermine the solution.

---

# 2. Actual dataset investigation

The following findings are **observed facts from the supplied CSV**, except where a measurement explicitly depends on a stated detection rule.

## 2.1 Dataset overview

| Metric | Observed value |
|---|---:|
| Total data records | **187** |
| Columns | **20** |
| Distinct source names | 5 |
| Unique `record_id` values | 187 |
| Unique `id` values | 91 |
| Distinct raw address strings | 133 |
| Distinct raw city strings | 27 |
| Cities after proposed normalization | 7 |
| States | 5 |
| Property types | 3 |
| Records containing at least one blank | 54 |
| Total blank cells | 59 |
| Rows with unexpected column counts | 0 |

The supplied clean CSV and JSON each contain 30 records.

We should use those clean files as structural references and testing examples. They are insufficient as a ground-truth lookup table for the messy dataset.

## 2.2 Actual schema

CSV values enter the system as text. The target types below are my proposed database representations.

| # | Column | Proposed type | Missing |
|---:|---|---|---:|
| 1 | `record_id` | Text | 0 |
| 2 | `id` | Text | 0 |
| 3 | `address` | Text | 0 |
| 4 | `city` | Text | 0 |
| 5 | `state` | Text | 0 |
| 6 | `zip` | Text | 12 |
| 7 | `property_type` | Text | 0 |
| 8 | `beds` | Integer | 20 |
| 9 | `baths` | Numeric | 21 |
| 10 | `sqft` | Integer | 6 |
| 11 | `year_built` | Integer | 0 |
| 12 | `lot_sqft` | Integer | 0 |
| 13 | `list_price` | Numeric(14,2) | 0 |
| 14 | `arv_estimate` | Numeric(14,2) | 0 |
| 15 | `repair_estimate` | Numeric(14,2) | 0 |
| 16 | `rent_estimate_monthly` | Numeric(14,2) | 0 |
| 17 | `days_listed` | Integer | 0 |
| 18 | `status` | Text | 0 |
| 19 | `source` | Text | 0 |
| 20 | `listed_date` | Date | 0 |

Two important implementation decisions follow from this schema.

- ZIP codes must remain strings to preserve leading zeros.
- Bathrooms must support fractional values such as `1.5` and `2.5`.

Money should use Python `Decimal` and PostgreSQL `NUMERIC` to avoid floating-point rounding errors.

## 2.3 Actual source distribution

The source labels below preserve the original spelling and capitalization.

| Raw source name | Records | Percentage |
|---|---:|---:|
| `manual entry` | 42 | 22.5% |
| `LEGACY` | 39 | 20.9% |
| `county_records` | 38 | 20.3% |
| `agent spreadsheet` | 37 | 19.8% |
| `Partner Feed` | 31 | 16.6% |
| **Total** | **187** | **100%** |

We can display standardized labels while retaining the original source values for provenance.

For example, `county_records` becomes **County Records** in the interface.

The dataset provides no verified source reliability ranking.

## 2.4 Missing values

| Field | Missing | Percentage |
|---|---:|---:|
| Bathrooms | 21 | 11.2% |
| Bedrooms | 20 | 10.7% |
| ZIP code | 12 | 6.4% |
| Square footage | 6 | 3.2% |
| All remaining fields | 0 | 0% |

**54 of 187 records, approximately 28.9%, contain at least one missing value.**

These counts overlap because some records have multiple missing fields.

Missing information should remain unknown until it can be reliably recovered or supplied by a reviewer. Replacing missing bedrooms with zero, for example, would introduce misleading data.

---

## 2.5 Formatting inconsistencies

### City names

The dataset contains 27 distinct raw city strings representing seven cities under a conservative normalization policy.

| Canonical city | Observed variations | Records after normalization |
|---|---|---:|
| Atlanta | `Atlanta`, `ATLANTA`, `atlanta`, `Atlanta ` | 45 |
| Kansas City | `Kansas City`, `KANSAS CITY`, `Kansas Cty`, `kansas city`, `Kansas City ` | 38 |
| Fort Worth | `Fort Worth`, `Ft Worth`, `FORT WORTH`, `fort worth`, `Fort Worth ` | 34 |
| Houston | `Houston`, `HOUSTON`, `houston`, `Houston ` | 32 |
| Dallas | `Dallas`, `DALLAS`, `dallas`, `Dallas ` | 17 |
| Memphis | `Memphis`, `MEMPHIS`, `memphis` | 13 |
| Indianapolis | `Indianapolis`, `indianapolis` | 8 |

Additional observations:

- 9 city values contain trailing whitespace.
- 50 city values are entirely uppercase or lowercase after trimming.
- `Kansas Cty` occurs 5 times.
- `Ft Worth` occurs twice.

The two spelling corrections are proposed explicit aliases. We should avoid automatically guessing unfamiliar city spellings.

### Addresses

Observed examples include:

| Raw variation | Proposed normalized representation |
|---|---|
| `1238 ASH DR` | `1238 Ash Dr` |
| `1238 Ash Drive` | `1238 Ash Dr` |
| `3954 Magnolia Street` | `3954 Magnolia St` |
| `923 Birch Avenue` | `923 Birch Ave` |
| `1525 HICKORY LN` | `1525 Hickory Ln` |

There are 19 completely uppercase address values and 10 addresses ending in the expanded suffixes Street, Avenue, Drive or Lane.

### Numeric formatting

| Problem | Observed example | Occurrences | Normalized value |
|---|---|---:|---|
| Currency symbols and separators | `$144,000.0` | 12 | `144000.00` |
| Square footage with units | `2,630 sqft` | 5 | `2630` |

These are appropriate automatic corrections when the entire input matches a recognized format.

### ZIP codes

| ZIP classification | Records |
|---|---:|
| Standard five-digit ZIP | 155 |
| Four-digit ZIP | 15 |
| ZIP+4 | 5 |
| Missing ZIP | 12 |
| **Total** | **187** |

Observed four-digit ZIP values include `3035`, `6414`, `7523` and `3818`.

**Important distinction:** ZIP+4 is a supported postal format. We should retain it and use its first five digits for location comparisons.

We cannot safely infer which digit is missing from a four-digit ZIP. Automatically adding a leading zero could create an incorrect address.

Additionally, a syntactically valid ZIP does not establish that it belongs to the supplied city. Geographic verification would require another reliable data source.

---

## 2.6 Numeric outliers

The dataset contains conspicuous price and area extremes.

### Listing price

| Value | Occurrences | Assessment |
|---|---:|---|
| $12 | 2 | Suspiciously low |
| $1,200 | 3 | Suspiciously low |
| $9,999,999 | 5 | Suspiciously high |
| **Total** | **10** | **5.3% of records** |

The remaining observed listing prices range from $94,000 to $428,000.

### Square footage

| Value | Occurrences | Assessment |
|---|---:|---|
| 120 sqft | 6 | Suspiciously small |
| 45,000 sqft | 4 | Suspiciously large |
| **Total** | **10** | **5.3% of records** |

The other nonblank square footage values range from 872 to 3,165 sqft.

There are **19 distinct records** containing at least one of these price or area extremes.

### Statistical cross-check

I also applied the conventional 1.5 × interquartile range method to the numeric fields.

| Field | Values flagged by IQR |
|---|---|
| List price | $428,000 and $9,999,999 |
| Square footage | 45,000 |
| Repair estimate | $70,000 |
| Remaining numeric fields | None |

This reveals a useful engineering lesson. A purely statistical detector misses the $12 prices and 120 sqft values while flagging potentially legitimate $428,000 properties.

**Recommendation:** Use transparent domain thresholds for the MVP. Treat extreme positive values as suspicious and require review. A statistical outlier alone does not establish that a value is wrong.

---

## 2.7 Date formats

All 187 rows contain a `listed_date`.

| Detected pattern | Example | Count |
|---|---|---:|
| `YYYY-MM-DD` | `2026-03-09` | 53 |
| `DD-MM-YYYY` | `17-11-2026` | 47 |
| `YYYY/MM/DD` | `2026/10/11` | 46 |
| `M/D/YYYY` | `5/25/2026` | 41 |
| **Total** | | **187** |

The day/month interpretation is inferred from unambiguous examples within each format family.

A value such as `02-04-2026` is ambiguous in isolation. Of the year-last dates, **39 could produce different calendar dates if the day and month were reversed.**

### Proposed parsing policy

- Interpret year-first dates as year-month-day.
- Interpret year-last hyphenated dates as day-month-year.
- Interpret year-last slash-separated dates as month-day-year.
- Normalize successful parses to ISO `YYYY-MM-DD`.
- Record the parsing rule used.
- Send unrecognized, contradictory or impossible dates for review.

This convention is supported by the supplied dataset. It remains an assumption that must be documented for future imports.

---

## 2.8 Suspected duplicates

This is the most important dataset finding.

I compared several grouping strategies programmatically.

| Grouping method | Distinct groups | Repeated groups |
|---|---:|---:|
| Supplied `id` | 91 | 50 |
| Exact raw address | 133 | 31 |
| Exact raw address + city + state | 153 | 27 |
| Normalized address + city + state | **120** | **30** |

The normalized comparison applied case normalization, city trimming, explicit city aliases and common address suffix normalization.

### Candidate duplicate distribution

| Group size | Number of groups | Records involved |
|---:|---:|---:|
| 1 | 90 | 90 |
| 2 | 8 | 16 |
| 3 | 7 | 21 |
| 4 | 15 | 60 |
| **Total** | **120** | **187** |

Under this matching rule:

- **30 suspected duplicate groups**
- **97 records involved in suspected duplicates**
- **67 potentially redundant records**
- **120 candidate property entities**

These are candidate matches. The dataset does not provide independently verified duplicate ground truth.

### Why the supplied `id` is dangerous

The [dataset documentation](https://github.com/manpow/intern-build-challenge/blob/main/data/README.md) explicitly warns that this identifier is unreliable.

The programmatic inspection confirms that **20 distinct ID values span multiple normalized property locations**.

For example:

| Supplied ID | Address |
|---|---|
| `P118` | 5085 Poplar Blvd |
| `P118` | 3466 Willow Ct |
| `P118` | 894 Oak St |

Using `id` as a unique database constraint or automatic merge key could incorrectly combine unrelated properties.

PropTrust should generate its own internal identifiers.

### Conflicts inside suspected duplicate groups

After normalizing numeric representations and ignoring missing values:

| Conflicting field | Candidate groups affected |
|---|---:|
| Listing date | 30 |
| Listing price | 8 |
| Square footage | 5 |
| Price or square footage | 11 |
| Bedrooms | 0 |
| Bathrooms | 0 |
| Valid five-digit ZIP base | 0 |
| Listing status | 0 |

All 30 candidate groups contain records from multiple sources.

### Real example from the dataset

**2765 Walnut Dr, Dallas, TX 75236**

| Record | Source | Listing price |
|---|---|---:|
| R0001 | Partner Feed | $147,000 |
| R0051 | agent spreadsheet | $147,000 |
| R0127 | manual entry | $1,200 |
| R0128 | county_records | $147,000 |

This is an excellent demonstration case for PropTrust.

The application could recommend $147,000 because three sources agree and the alternative is an extreme value. A reviewer would still confirm the decision, with all four original records preserved.

---

# 3. Mandatory requirements versus optional features

## 3.1 Mandatory Track 3 requirements

Derived from the [official Track 3 specification](https://github.com/manpow/intern-build-challenge/blob/main/tracks/03-messy-property-data.md).

| Requirement | Proposed implementation |
|---|---|
| Import messy data through the product | CSV upload form |
| Report issues before and after cleaning | Interactive import summary with problem counts |
| Detect and handle duplicates | Deterministic normalized location matching |
| Human review queue | Persistent queue of unresolved records and duplicate groups |
| Approve records | Approve valid records or acknowledge warnings |
| Reject records | Exclude records with recorded reasons |
| Edit records | Validated correction form |
| Export clean data | Download canonical CSV |
| Test data rules | pytest validation and deduplication tests |
| Explain cleaning decisions | Field-level audit history |

## 3.2 Mandatory general requirements

| Requirement | Implementation or deliverable |
|---|---|
| Working deployed URL | Publicly accessible FastAPI application |
| Complete user journey | Upload → Analyze → Review → Export |
| Persistent data | Managed PostgreSQL database |
| Mobile usability | Responsive server-rendered pages |
| Core logic tests | pytest suite |
| Accessible repository | Public or shared GitHub repository |
| Clear documentation | Project README |
| AI interaction history | Exported history or transcript |
| One-page AI log | Completed official template |
| One-page decision log | Completed official template |
| Video walkthrough | 3–5 minute narrated demonstration |
| Submission information | Identity, links, timing and actual effort |

## 3.3 Optional features

The official specification presents these as opportunities for differentiation.

| Feature | Value | Recommendation |
|---|---|---|
| Source quality breakdown | High | Include if core flow is stable |
| Side-by-side duplicate comparison | High | Include a simple version |
| Import history | High | Include through import batches |
| Full rollback | Medium | Defer |
| Editable validation rules | Medium | Defer |
| AI-assisted matching | Low for this dataset | Defer |
| Historical quality trend chart | Medium | Defer |
| External address verification | Medium | Defer |
| Authentication and permissions | Low for synthetic demo | Defer |
| Background processing | Low at this scale | Defer |

My recommendation is to spend our optional-feature budget on **source quality reporting and explainable duplicate comparisons**.

They demonstrate business understanding without introducing external dependencies.

---

# 4. Proposed product experience

## Target user

A property operations analyst responsible for consolidating listing information received from multiple sources.

The analyst needs to answer five questions quickly:

1. What data arrived?
2. What was wrong with it?
3. What did the system fix?
4. What still requires my judgment?
5. Which properties can I confidently export?

## Core workflow

```text
        Upload CSV
             │
             ▼
    Validate file structure
             │
             ▼
     Preserve raw records
             │
             ▼
   Normalize and validate
             │
             ▼
     Detect duplicates
             │
             ▼
     Data quality summary
             │
       ┌─────┴─────┐
       ▼           ▼
   Ready data   Review queue
                   │
           Approve / Edit
           Reject / Merge
                   │
       ┌───────────┘
       ▼
   Export clean CSV
```

## Proposed screens

### Screen 1 — Dashboard and import

- Upload CSV.
- Load the supplied sample dataset.
- View recent imports.
- Display a short explanation of the workflow.

A sample-data button would allow evaluators to experience the product immediately while retaining full CSV upload functionality.

### Screen 2 — Import report

Using the observed dataset, an initial report could show:

| Records imported | Candidate duplicate groups | Records with blanks | Extreme numeric records |
|---:|---:|---:|---:|
| **187** | **30** | **54** | **19** |

Below these summary cards:

- Data quality score.
- Before-and-after issue breakdown.
- Automatic correction counts.
- Pending review count.
- Source-level quality breakdown.
- Review and export actions.

Final post-cleaning counts must be calculated by the implemented pipeline. I would avoid predicting them before the rules are approved and tested.

### Screen 3 — Review queue

Each review item should explain the issue and display the relevant evidence.

| Property | Problem | Suggested action |
|---|---|---|
| 2765 Walnut Dr | Conflicting prices | Compare sources |
| Property with four-digit ZIP | Invalid ZIP | Correct ZIP |
| Property with missing bedrooms | Missing information | Edit or acknowledge |
| Property with 45,000 sqft | Suspicious area | Verify value |

The queue should support filtering by issue type and review status.

### Screen 4 — Property review and history

A reviewer can:

- Compare source records.
- Inspect original and normalized values.
- Choose between conflicting values.
- Enter a correction.
- Approve or reject a property.
- Confirm duplicates or mark them as separate.
- Inspect previous decisions.

On mobile, source comparisons should stack vertically.

---

# 5. Recommended business rules and assumptions

Everything in this section is a **proposed business decision**, subject to your approval.

## 5.1 What constitutes a valid record?

I recommend separating three levels of data quality.

| Severity | Meaning | Consequence |
|---|---|---|
| Error | Required data is missing or structurally invalid | Blocks export until corrected |
| Warning | Data is plausible but suspicious or incomplete | Requires review or documented acknowledgment |
| Informational | A safe transformation was applied | Logged automatically |

### Proposed validation matrix

| Field | Proposed rule | Failure severity |
|---|---|---|
| Address | Nonempty | Error |
| City | Nonempty | Error |
| State | Recognized US state abbreviation | Error |
| ZIP | Five digits or ZIP+4 | Warning if missing or malformed |
| Property type | Nonempty | Error if missing, warning if unfamiliar |
| Beds | Nonnegative integer | Warning if missing, error if invalid |
| Baths | Nonnegative numeric | Warning if missing, error if invalid |
| Square footage | Positive integer | Error if missing or invalid |
| Square footage | 300–10,000 sqft | Warning outside range |
| List price | Positive monetary amount | Error if missing or invalid |
| List price | $10,000–$2,000,000 | Warning outside range |
| Year built | Positive and no later than current year plus one | Warning outside expected range |
| Lot size | Positive when supplied | Warning if implausible |
| Estimates | Nonnegative when supplied | Warning if invalid |
| Days listed | Nonnegative integer | Warning if invalid |
| Status | Recognized listing status | Warning if unfamiliar |
| Listed date | Recognized, valid calendar date | Warning if missing or unparseable |
| Source | Nonempty | Error |

The proposed ranges are configurable application assumptions for residential property data. They are not official challenge thresholds or universal real estate rules.

A $9,999,999 property could be legitimate. A reviewer should be able to approve it with a reason.

## 5.2 Which corrections can be automated?

### Safe automatic corrections

| Input | Output |
|---|---|
| ` Dallas ` | `Dallas` |
| `ATLANTA` | `Atlanta` |
| `Ft Worth` | `Fort Worth` |
| `Kansas Cty` | `Kansas City` |
| `$144,000.0` | `144000.00` |
| `2,630 sqft` | `2630` |
| `17-11-2026` | `2026-11-17` |
| `tx` | `TX` |

For duplicate records, a missing field can be filled from another confirmed matching record when all available valid values agree. The contributing source must be recorded.

### Corrections requiring human judgment

- Conflicting valid prices.
- Conflicting physical attributes.
- Incomplete ZIP codes without reliable corroboration.
- Extreme but possible values.
- Ambiguous property identity.
- Unrecognized date formats.
- Unknown city spelling corrections.
- Missing required information that cannot be recovered.

### Corrections we should avoid

- Substituting zero for missing values.
- Guessing missing ZIP digits.
- Averaging conflicting prices.
- Automatically replacing outliers with the median.
- Silently deleting duplicate rows.
- Using the clean reference dataset to overwrite incoming data.

---

# 6. Duplicate detection strategy

## Approach A — Deterministic normalized matching

Construct a property identity key using:

```text
Normalized address
+ Normalized city
+ State
```

Retain apartment and unit identifiers as part of the address.

Use a valid ZIP as corroborating evidence. Conflicting valid ZIPs should prevent automatic consolidation and trigger review.

### Advantages

- Easy to explain.
- Deterministic.
- Fast.
- Straightforward to test.
- Requires no additional service.
- Performs well on the supplied dataset.

### Limitations

- Can miss spelling mistakes.
- Depends on normalization quality.
- Cannot reliably resolve missing unit identifiers.
- A property may have multiple legitimate listings over time.

## Approach B — Fuzzy string matching

Use a similarity library such as RapidFuzz to compare addresses within a geographic region.

Example:

| Address A | Address B | Possible interpretation |
|---|---|---|
| 123 Main Street | 123 Main St | Same property |
| 123 Main Street | 123 Mian Street | Possible typo |
| 123 Main Street | 128 Main Street | Different properties |
| 123 Main St Apt 1 | 123 Main St Apt 2 | Different units |

### Advantages

- Can identify typographical variations.
- Handles more diverse input data.
- Potentially increases duplicate recall.

### Limitations

- Similarity thresholds require calibration.
- Similar-looking addresses may represent different properties.
- Results are harder to explain.
- Additional tests and review safeguards are required.

## Comparison

| Criterion | Deterministic | Fuzzy |
|---|---|---|
| Implementation effort | Low | Medium |
| Explainability | Excellent | Moderate |
| Typo tolerance | Limited | High |
| False-positive merge risk | Lower with safeguards | Higher without safeguards |
| Testing complexity | Low | Medium–high |
| Fitness for assessment | **Excellent** | Optional extension |

### Recommendation

Use **Approach A for the MVP**.

The observed deterministic method already identifies 30 candidate groups involving 97 records.

The business cost of incorrectly merging unrelated properties is greater than the cost of leaving an uncertain match in the review queue.

### Duplicate safeguards

1. Never merge based solely on supplied `id`.
2. Preserve street numbers.
3. Preserve apartment and unit numbers.
4. Do not automatically merge conflicting valid ZIP codes.
5. Do not discard the original records.
6. Allow reviewers to mark suggested duplicates as separate properties.
7. Keep listing history and physical property identity conceptually separate.

---

# 7. Conflict resolution policy

## Proposed business assumption

PropTrust produces **one consolidated property snapshot per confirmed property within an import**.

It does not attempt to reconstruct complete historical listing events.

This distinction matters because all 30 suspected duplicate groups contain differing listing dates.

### Field-level conflict policy

| Situation | Action |
|---|---|
| All nonmissing values agree | Adopt the agreed value |
| One record is missing a value and others agree | Fill from corroborating records |
| Multiple valid prices disagree | Recommend a value and require confirmation |
| Multiple physical attributes disagree | Require human review |
| One value is clearly malformed | Exclude it from recommendations and log why |
| Multiple valid listing dates | Retain all source dates and use the latest valid date for the snapshot |
| Conflicting valid ZIPs | Require identity review |
| No reliable value is available | Leave missing and apply validation rules |

### Source precedence

I recommend **avoiding a universal source ranking**.

The dataset does not establish that County Records is consistently more accurate than Partner Feed, manual entry or another source.

For disputed values, the system can suggest the value supported by the most distinct sources. A tie should result in no preferred recommendation.

A majority is evidence, not proof.

This avoids giving one unreliable feed permanent authority and prevents repeated records from a single source from dominating a recommendation.

### Automatic consolidation

Automatically consolidate high-confidence identity matches only when:

- Location and unit information agree.
- Valid ZIP values do not conflict.
- Required property attributes do not conflict.
- Business-critical values agree.
- Remaining differences can be resolved by documented rules.

Otherwise, the group becomes a review item.

Every consolidation must retain links to its contributing raw records.

---

# 8. What qualifies for export?

## Proposed record lifecycle

| Status | Meaning | Exportable |
|---|---|---|
| `READY` | Passed all required rules automatically | Yes |
| `NEEDS_REVIEW` | Contains unresolved issues | No |
| `APPROVED` | Reviewer accepted or corrected the record | Yes |
| `REJECTED` | Reviewer excluded the record | No |
| `MERGED` | Source candidate consolidated into another record | No |

A record may be exported only when:

- It is `READY` or `APPROVED`.
- It has no unresolved blocking errors.
- All warnings have been resolved or explicitly acknowledged.
- Duplicate identity decisions are complete.
- It represents an active canonical property.

Approval must never bypass a blocking validation error.

### Proposed export contents

The clean CSV should contain:

- Internal property identifier.
- Normalized property attributes.
- ISO-formatted dates.
- Numeric monetary values without currency symbols.
- Contributing source names.
- Original record identifiers.
- Review status.

An approved record with an acknowledged missing optional field should export that field as blank.

The export page should state how many records are included and how many remain excluded, grouped by reason.

CSV output must also handle spreadsheet formula injection in untrusted text fields.

---

# 9. How data quality will be measured

The official brief deliberately leaves this definition open.

I recommend two complementary metrics.

## Metric 1 — Data quality score

Measure the percentage of input records with no unresolved quality problems.

\[
\text{Quality Score} =
\frac{\text{Input records without unresolved issues}}
{\text{Total input records}}
\times 100
\]

Calculate it at three stages:

1. Before automatic cleaning.
2. After automatic cleaning.
3. After human review.

Use the original input population as the denominator throughout. A correctly consolidated source row can count as resolved. Rejected rows remain visible as failed input records.

This prevents the score from improving simply because problematic records were deleted.

Each input row counts at most once in the score, regardless of how many issues it contains.

## Metric 2 — Export readiness

\[
\text{Export Readiness} =
\frac{\text{Exportable canonical properties}}
{\text{Active candidate properties}}
\times 100
\]

The dashboard must also show rejected counts separately.

This metric answers a different operational question: how much of the consolidated dataset can the analyst use now?

## Before-and-after reporting

The following illustrates the proposed reporting structure. Only the initial values below are observed.

| Problem type | Before | After automatic cleaning | After review |
|---|---:|---:|---:|
| Missing ZIP | 12 | Computed | Computed |
| Malformed ZIP | 15 | Computed | Computed |
| Missing bedrooms | 20 | Computed | Computed |
| Missing bathrooms | 21 | Computed | Computed |
| Missing square footage | 6 | Computed | Computed |
| Price formatting | 12 | Computed | Computed |
| Area formatting | 5 | Computed | Computed |
| Extreme price | 10 | Computed | Computed |
| Extreme area | 10 | Computed | Computed |
| Candidate duplicate groups | 30 | Computed | Computed |

Counts should be kept at a consistent unit for each issue type. Duplicate groups and affected rows must be labeled separately.

### Optional source quality reporting

Calculate the initial row-level quality score independently for each source.

This would allow a manager to identify which feeds produce the most problems and monitor whether data quality improves across imports.

We should avoid displaying an invented source reliability score before the full validation pipeline runs.

---

# 10. Minimal technical architecture

## Recommended technology stack

| Layer | Technology | Reason |
|---|---|---|
| Language | Python 3.12 | Suitable for data processing and web development |
| Web framework | FastAPI | Routing, request validation and file handling |
| Database | PostgreSQL | Durable relational storage and JSONB support |
| ORM | SQLAlchemy 2.x | Explicit models and transactions |
| Database driver | Psycopg 3 | PostgreSQL connectivity |
| Templates | Jinja2 | Server-rendered HTML |
| Styling | Responsive CSS or Bootstrap 5 | Fast mobile-friendly implementation |
| CSV processing | Python `csv` module | Sufficient for this dataset |
| Validation | Python functions and Pydantic | Testable data rules |
| Testing | pytest and FastAPI TestClient | Logic and workflow verification |
| Migrations | Alembic | Repeatable database setup |
| Application server | Uvicorn | FastAPI execution |
| Hosting | Railway with PostgreSQL | Proposed deployment target |

Hosting costs and account availability should be confirmed when deployment begins.

## Architecture diagram

```text
┌──────────────────────────────────────────┐
│               Browser                    │
│       Responsive HTML and CSS            │
└───────────────────┬──────────────────────┘
                    │ HTTP forms
                    ▼
┌──────────────────────────────────────────┐
│             FastAPI Application          │
│                                          │
│  Import     Dashboard    Review   Export │
│  Routes     Routes       Routes   Routes │
│                                          │
│            Jinja2 Templates              │
├──────────────────────────────────────────┤
│            Business Logic                │
│                                          │
│  CSV Parser          Normalization       │
│  Validation          Duplicate Detection │
│  Conflict Resolution Quality Metrics     │
│  Audit Logging       CSV Export          │
├──────────────────────────────────────────┤
│             SQLAlchemy ORM               │
└───────────────────┬──────────────────────┘
                    │
                    ▼
┌──────────────────────────────────────────┐
│            PostgreSQL Database           │
│                                          │
│ Imports          Raw Records             │
│ Properties       Source Links            │
│ Issues           Audit Events            │
└──────────────────────────────────────────┘
```

### Why this architecture fits

The application is a single deployable service with one database.

At 187 records, synchronous CSV processing is sufficient. We can impose reasonable file-size and row-count limits for the demo.

The architecture does not require React, Redis, Celery, a separate API client, vector databases or runtime LLM calls.

Deterministic Python rules will be easier to verify, explain and reproduce.

## Proposed repository structure

This is a design proposal only. These files have not been created.

```text
proptrust/
├── app/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── routes/
│   │   ├── imports.py
│   │   ├── review.py
│   │   └── exports.py
│   ├── services/
│   │   ├── ingestion.py
│   │   ├── normalization.py
│   │   ├── validation.py
│   │   ├── deduplication.py
│   │   ├── quality.py
│   │   └── audit.py
│   ├── templates/
│   └── static/
├── migrations/
├── tests/
│   ├── test_normalization.py
│   ├── test_validation.py
│   ├── test_deduplication.py
│   └── test_workflow.py
├── data/
├── README.md
├── AI_LOG.md
├── DECISION_LOG.md
├── requirements.txt
└── .env.example
```

We should keep business logic independent of HTTP requests so that most tests can run without starting the web application.

---

# 11. Proposed database schema

I recommend six tables.

## 11.1 Entity relationships

```text
imports
   │
   ├───────────────┐
   │               │
   ▼               ▼
raw_records     properties
   │               │
   └───────┬───────┘
           ▼
    property_sources

raw_records ─────┐
                 ├────► issues
properties ──────┘

imports / raw_records / properties
                 │
                 ▼
            audit_events
```

## Table 1 — `imports`

Represents one uploaded dataset.

| Column | Purpose |
|---|---|
| `id` | Internal primary key |
| `filename` | Original filename |
| `file_hash` | Detect repeated uploads |
| `status` | Processing, completed or failed |
| `total_rows` | Original record count |
| `initial_summary` | JSONB baseline issue counts |
| `automatic_summary` | JSONB post-cleaning counts |
| `rules_version` | Processing rules used |
| `created_at` | Import timestamp |
| `completed_at` | Completion timestamp |

Every uploaded file receives an independent import batch.

## Table 2 — `raw_records`

Preserves the original input.

| Column | Purpose |
|---|---|
| `id` | Internal primary key |
| `import_id` | Parent import |
| `row_number` | Original CSV position |
| `external_record_id` | Supplied `record_id` |
| `external_property_id` | Supplied `id` |
| `source` | Original source label |
| `raw_data` | JSONB containing all original field strings |
| `created_at` | Ingestion timestamp |

**Raw records are immutable.**

For example, the value `$144,000.0` remains available exactly as parsed from its CSV field, even after normalization.

JSONB preserves the original field values. Exact file bytes, quoting and line endings would require separate file storage if that became necessary.

## Table 3 — `properties`

Represents the current canonical property snapshot.

| Column | Purpose |
|---|---|
| `id` | Generated internal property identifier |
| `import_id` | Owning import |
| `match_key` | Normalized location key |
| `address`, `city`, `state`, `zip` | Normalized location |
| `property_type`, `beds`, `baths` | Property details |
| `sqft`, `year_built`, `lot_sqft` | Physical attributes |
| `list_price` | Canonical price |
| Estimate fields | Canonical numeric estimates |
| `days_listed`, `status`, `listed_date` | Listing information |
| `review_status` | Current workflow state |
| `field_provenance` | JSONB linking values to contributing records |
| `created_at`, `updated_at` | Timestamps |

The match key should be indexed but should not have an unconditional unique constraint. A reviewer may determine that two similar addresses represent separate properties.

Fields can remain nullable while an invalid property is awaiting correction. Export validation enforces completeness.

## Table 4 — `property_sources`

Preserves the relationship between canonical properties and raw input records.

| Column | Purpose |
|---|---|
| `property_id` | Canonical property |
| `raw_record_id` | Contributing original record |
| `match_method` | Reason for association |
| `created_at` | Association timestamp |

This allows one canonical property to represent multiple source rows without losing their identities.

## Table 5 — `issues`

Represents detected quality problems and review work.

| Column | Purpose |
|---|---|
| `id` | Primary key |
| `import_id` | Owning batch |
| `raw_record_id` | Affected raw record, if applicable |
| `property_id` | Affected property, if applicable |
| `issue_code` | Machine-readable problem type |
| `field_name` | Affected field |
| `severity` | Error, warning or informational |
| `message` | Human-readable explanation |
| `suggested_value` | Optional recommendation |
| `status` | Open, auto-fixed, resolved or acknowledged |
| `resolution_reason` | Explanation of resolution |
| `created_at`, `resolved_at` | Timestamps |

Examples of issue codes:

- `MISSING_ZIP`
- `INVALID_ZIP`
- `PRICE_OUTLIER`
- `MISSING_BEDS`
- `DUPLICATE_CANDIDATE`
- `PRICE_CONFLICT`
- `DATE_FORMAT_NORMALIZED`

The review queue can be derived from unresolved issues and property status. A separate queue table is unnecessary.

## Table 6 — `audit_events`

Provides a chronological, append-only explanation of decisions.

| Column | Purpose |
|---|---|
| `id` | Event identifier |
| `import_id` | Related import |
| `property_id` | Related property |
| `raw_record_id` | Related original record |
| `actor` | System or demo reviewer |
| `action` | Normalize, merge, edit, approve or reject |
| `field_name` | Changed field |
| `old_value` | Previous value |
| `new_value` | Replacement value |
| `reason` | Business explanation |
| `created_at` | Event timestamp |

### Illustrative audit history

These are examples of proposed application behavior.

| Actor | Action | Before | After | Reason |
|---|---|---|---|---|
| System | Normalize city | `DALLAS` | `Dallas` | Standardized casing |
| System | Normalize price | `$144,000.0` | `144000.00` | Parsed USD formatting |
| System | Flag price | `1200` | Unchanged | Below expected residential range |
| Reviewer | Resolve conflict | Multiple values | `147000.00` | Three sources agree |
| Reviewer | Approve | Needs review | Approved | Conflicts resolved |

Without authentication, the audit trail can distinguish automated changes from demo reviewer actions. It cannot verify an individual reviewer's identity. That limitation should be documented.

---

# 12. Preventing bad imports from corrupting good data

The challenge explicitly asks how a bad import should be handled.

I recommend **batch isolation and transactional processing**.

### Proposed safeguards

1. Validate headers before processing.
2. Reject empty files and incompatible CSV structures with actionable messages.
3. Preserve original rows before normalization.
4. Process every import in its own database scope.
5. Never overwrite a previous import automatically.
6. Use database transactions for processing and review decisions.
7. Roll back failed processing and retain an import failure status.
8. Warn about repeated file hashes.
9. Revalidate edited fields before approval.
10. Export only from the selected import.

An invalid row should normally become a review item. A structurally unusable file should fail the import.

For the demo, I recommend a maximum upload size of 5 MB and a maximum of 5,000 rows. These are proposed operational limits, well above the supplied dataset.

---

# 13. Testing strategy

The challenge requires core logic tests. I recommend testing both the individual rules and the complete workflow.

## Priority 1 — Normalization

| Test | Expected behavior |
|---|---|
| ` Dallas ` | Becomes `Dallas` |
| `Kansas Cty` | Becomes `Kansas City` |
| `$144,000.0` | Becomes decimal `144000.00` |
| `2,630 sqft` | Becomes integer `2630` |
| `17-11-2026` | Becomes `2026-11-17` |
| `5/25/2026` | Becomes `2026-05-25` |
| `02-04-2026` | Follows documented date convention |
| `01234` | Preserves leading zero |
| Normalizing an already normalized value | Produces no additional change |

## Priority 2 — Validation

- Missing ZIP generates a warning.
- Four-digit ZIP is flagged.
- ZIP+4 is accepted.
- Negative price blocks export.
- $12 price requires review.
- 45,000 sqft requires review.
- Missing beds remain unknown.
- Fractional bathrooms are preserved.
- Invalid calendar dates are flagged.
- Unfamiliar numeric text is not silently converted.

## Priority 3 — Duplicate detection

- `Street` and `St` match.
- Different casing matches.
- Different house numbers do not match.
- Different apartment numbers do not match.
- Identical external IDs with different addresses do not merge.
- Different valid ZIPs prevent automatic consolidation.
- Conflicting prices require review.
- Unanimous values fill missing fields with provenance.
- Repeated records from one source do not receive extra voting power.

## Priority 4 — Workflow and persistence

- Importing the supplied CSV preserves all 187 raw records.
- The proposed normalized matching rule reproduces the 30 observed candidate groups.
- Approval survives refresh.
- Corrections generate audit events.
- Rejected properties do not appear in exports.
- Unresolved duplicates do not produce multiple exported rows.
- Failed imports leave previous batches unchanged.
- Repeated uploads do not corrupt existing decisions.
- Export handles formula-like text safely.

## Priority 5 — Deployment verification

After implementation:

- Open the deployed URL in a private browser window.
- Upload a new CSV through the interface.
- Resolve an actual duplicate conflict.
- Download and inspect the resulting CSV.
- Refresh the page and verify persistence.
- Redeploy and verify persistence again.
- Test the mobile layout.

These are proposed tests. None have been implemented or executed yet.

---

# 14. Deployment strategy

## Recommended initial choice

**Railway application service with a PostgreSQL database**, subject to account availability and cost confirmation.

```text
GitHub repository
        │
        ▼
Railway application
FastAPI + Uvicorn
        │
        ▼
Managed PostgreSQL
```

### Why deploy early?

Deployment is a mandatory deliverable, and shipping accounts for 20 assessment points.

The first working deployment should happen before the application is feature-complete. This gives us time to discover dependency, environment variable, migration and database connectivity problems.

### Environment configuration

- `DATABASE_URL`
- `SECRET_KEY`
- `APP_ENV`
- `MAX_UPLOAD_SIZE`

Secrets should be stored in deployment environment variables and excluded from Git.

### Deployment fallback

If the preferred hosting provider presents an account or provisioning blocker, use a compatible Python web host and managed PostgreSQL provider.

The application should depend on a database connection string and environment configuration rather than provider-specific application APIs.

---

# 15. Prioritized implementation plan

I recommend targeting **5 hours and 30 minutes of remaining implementation and submission preparation**, with a small contingency if the total assessment effort allows it.

The actual time already spent on investigation should be included in the official effort log.

| Phase | Duration | Deliverable | Priority |
|---|---:|---|---|
| 1. Project setup | 20 min | FastAPI scaffold, configuration, dependencies | P0 |
| 2. Database and first deployment | 35 min | PostgreSQL models, migrations, live health check | P0 |
| 3. CSV ingestion | 25 min | Upload form, batch creation, immutable raw storage | P0 |
| 4. Normalization and validation | 40 min | Cleaning rules, issue detection, unit tests | P0 |
| 5. Duplicate handling | 35 min | Matching, conflict identification, provenance | P0 |
| 6. Dashboard | 30 min | Before-and-after reporting, quality metrics | P0 |
| 7. Human review | 45 min | Approve, edit, reject, merge, audit history | P0 |
| 8. Export | 15 min | Clean CSV download | P0 |
| 9. Integration and deployment checks | 30 min | Workflow tests, mobile and persistence verification | P0 |
| 10. Documentation | 30 min | README, AI log, decision log | P0 |
| 11. Walkthrough and submission | 25 min | Video recording and final submission checks | P0 |
| **Total** | **330 min** | **5 hours 30 minutes** | |

### If we run behind schedule

Cut features in this order:

1. Historical trend charts.
2. Source quality visualizations.
3. Advanced filtering.
4. Elaborate duplicate comparison layouts.
5. Additional visual polish.
6. Convenience features such as sample-data loading.

Protect import, validation, deduplication, review, export, persistence, tests, deployment and submission materials.

### Definition of done

- [ ] Application is accessible through a working public URL.
- [ ] Original messy CSV can be imported through the interface.
- [ ] Compatible unseen CSV files can be processed.
- [ ] All raw records and source information are preserved.
- [ ] Quality problems are counted before and after processing.
- [ ] Duplicate detection is deterministic and explainable.
- [ ] Human decisions persist.
- [ ] Changes have an audit history.
- [ ] Only eligible canonical properties are exported.
- [ ] Core tests pass.
- [ ] Application works on mobile.
- [ ] Data survives redeployment.
- [ ] All required submission materials are complete.

---

# 16. AI usage and assessment strategy

Since AI usage and verification represent 25 points, we should deliberately document how our collaboration improves the product.

## Proposed division of responsibilities

| Responsibility | Product owner — You | AI engineering partner — Me |
|---|---|---|
| Business assumptions | Approve | Research and recommend |
| Product scope | Decide | Identify tradeoffs |
| Architecture | Approve | Design and implement |
| Validation policy | Decide | Implement and test |
| Duplicate policy | Decide | Compare and verify |
| Code development | Review | Implement |
| Testing | Challenge assumptions | Generate and execute |
| Deployment | Own hosting decisions | Configure and troubleshoot |
| Walkthrough | Present and explain | Prepare demonstration outline |

### Valuable evidence for the AI log

The current investigation already provides useful material:

- Programmatically verifying the actual dataset rather than relying on the approximate record count.
- Demonstrating why the supplied property ID is unsafe.
- Identifying the limitations of statistical outlier detection.
- Distinguishing ZIP+4 from malformed ZIP codes.
- Recognizing ambiguity in mixed date formats.
- Challenging automatic source rankings.

The official AI log asks for a concrete example where AI was wrong. We should document an actual mistake and its correction when one occurs during the work. We should not manufacture one.

We should also preserve this conversation as part of the required interaction history.

---

# 17. Decisions requiring your approval

These are the principal technical and product decisions I recommend adopting.

| ID | Decision | Recommended choice |
|---|---|---|
| D1 | Product scope | CSV cleaning, review and export platform |
| D2 | Architecture | FastAPI monolith with Jinja2 and PostgreSQL |
| D3 | Dataset identity | Generated internal IDs |
| D4 | Duplicate detection | Normalized address, city and state with ZIP and unit safeguards |
| D5 | Duplicate scope | Within each import |
| D6 | Conflict resolution | Agreement-based recommendations and human confirmation |
| D7 | Automatic corrections | Deterministic formatting and corroborated missing values |
| D8 | Missing optional fields | Warning with explicit acknowledgment |
| D9 | Price thresholds | $10,000–$2,000,000 |
| D10 | Area thresholds | 300–10,000 sqft |
| D11 | Date interpretation | Explicit format-based parsing |
| D12 | Multiple listing dates | Latest valid date for the property snapshot, preserve originals |
| D13 | Quality measurement | Issue-free input rate and export readiness |
| D14 | Raw data preservation | Immutable JSONB input records with source links |
| D15 | Auditability | Append-only field-level event history |
| D16 | Deployment | Railway and PostgreSQL, subject to provisioning |
| D17 | Authentication | Public synthetic-data demo with an identified demo reviewer role |
| D18 | Optional differentiation | Source quality breakdown and simple duplicate comparisons |

---

## Final recommendation

PropTrust should deliver one compelling demonstration:

> An analyst uploads 187 messy property records, immediately understands the quality problems, sees what the system corrected automatically, resolves a conflicting listing with supporting evidence, and exports a consolidated dataset with a traceable history.

That demonstration directly addresses the business problem, covers the mandatory requirements and provides a strong explanation of our engineering judgment.

**Repository status:** Unmodified. No application code, project files, database resources or deployments have been created.

**Next step:** Your review and approval of decisions D1–D18. I will wait for your approval before beginning implementation.

---

## Candidate · 2026-12-28 02:46:09 UTC

```text
Before proceeding, I want to establish the following
engineering principles.

1. Raw source records must remain immutable.

2. Safe normalization should be deterministic and
   idempotent. Running the same normalization twice
   should not introduce additional changes.

3. Invalid values must be distinguished from suspicious
   values. A syntactically valid but improbable property
   price should not automatically be treated as incorrect.

4. Duplicate detection must use normalized property
   identity, not merely matching prices or similar
   addresses. Preserve apartment and unit identifiers.

5. Exact duplicates may be automatically consolidated
   only when property identity is sufficiently established
   and substantive fields do not conflict.

6. Conflicting values from separate sources must not be
   arbitrarily resolved based on unsupported assumptions
   about source reliability. Preserve the alternatives
   and send material conflicts to human review.

7. Every automated modification and human decision must
   be auditable with original value, revised value,
   rule or reason, timestamp, and source lineage.

8. Pending review, rejected, and invalid records must
   not appear in the trusted-data export.

9. Imports must be isolated so that a malformed or
   unsuccessful later import cannot corrupt previously
   processed data.

10. Data quality metrics must use explicit denominators
    and distinguish the number of affected records from
    the number of individual validation findings.

Challenge these decisions where appropriate.

Identify weaknesses, counterexamples, and any additional
assumptions needed to turn them into executable business
rules. Then present the final proposed rule definitions
and acceptance criteria before implementation.
```

---

## Codex response · 2026-12-28 02:49:37 UTC

# PropTrust — Business Rules and Acceptance Criteria

**Status:** Proposed for approval
**Scope:** Track 3 — Messy Property Data
**Implementation status:** Not started

Your ten principles establish a strong foundation. I recommend adopting all ten, with some refinements to address edge cases and make their behavior testable.

The most important distinction for PropTrust is between **data that has been standardized, data that has been validated, and data that has been verified**.

A successfully parsed property price can still be suspicious. Two records can describe the same property while containing competing information. Human approval can resolve uncertainty without establishing objective truth.

Our implementation should preserve those distinctions.

---

# 1. Critical review of the proposed principles

| # | Principle | Assessment | Recommended refinement |
|---|---|---|---|
| 1 | Immutable raw records | Adopt | Preserve original field values and import identity independently of processed records. |
| 2 | Deterministic, idempotent normalization | Adopt | Version normalization rules and prevent repeated processing from generating redundant audit events. |
| 3 | Invalid versus suspicious values | Adopt | Separate structural validity, completeness and plausibility. |
| 4 | Normalized property identity | Adopt with safeguards | Define minimum identity evidence and explicitly handle missing unit information. |
| 5 | Automatic consolidation | Tighten | Define substantive fields, distinguish missing values from conflicts, and require sufficient identity evidence. |
| 6 | Human resolution of conflicts | Adopt | Distinguish equivalent representations from genuine disagreements. |
| 7 | Complete auditability | Adopt | Include group membership changes, provenance and decisions that do not modify values. |
| 8 | Trusted-data export | Adopt | Establish a centralized export eligibility rule that approval cannot bypass. |
| 9 | Import isolation | Adopt | Define transaction boundaries, repeated uploads and failure behavior. |
| 10 | Explicit quality metrics | Adopt | Separate raw-record metrics, findings, canonical properties and review workload. |

---

# 2. Weaknesses and counterexamples

## 2.1 An immutable raw record is not necessarily reproducible

Suppose the original CSV contains:

```text
"$144,000.0"
```

The application converts it to:

```text
144000.00
```

Storing only the parsed decimal loses the original representation.

Even storing original fields as JSONB does not preserve CSV quotation marks, encoding, column order or line endings.

### Recommendation

Preserve three layers of information.

| Layer | Information preserved |
|---|---|
| Original import | Original file bytes, filename, checksum, timestamp |
| Raw record | Original field strings, row number and source identifiers |
| Processed property | Normalized and reviewed business values |

Given the small expected file sizes, storing the original upload in PostgreSQL using `BYTEA` is reasonable for the MVP.

Raw records and original file contents should be insert-only through the application. A database-level protection against updates and deletes on raw records would provide additional assurance.

**Tradeoff:** Original file storage introduces some redundancy, but it makes exact reproduction and investigation possible.

---

## 2.2 Idempotence can fail in subtle ways

Consider a poorly implemented currency normalizer.

| Input | First execution | Second execution |
|---|---|---|
| `$144,000.00` | `144000.00` | `14400000` |

The second execution incorrectly removes the decimal separator.

Other risks include:

- Repeatedly expanding address abbreviations.
- Applying aggressive title casing to names such as `McAllen`.
- Creating duplicate audit events even when values remain unchanged.
- Parsing an already normalized ISO date using another convention.
- Treating an existing normalized value as a new correction.

### Recommendation

For a fixed normalization rules version:

\[
N(N(x)) = N(x)
\]

Additionally:

- A transformation is logged only when the value changes.
- Normalization must not depend on database contents, random ordering or the current date.
- Original raw values must remain available.
- Reprocessing cannot overwrite a human decision.

Validation that depends on time, such as evaluating the year built, should use a recorded import reference date.

This is a case where **value idempotence and processing idempotence are separate requirements**.

---

## 2.3 An improbable value may be genuine

Consider these prices:

| Value | Possible interpretation |
|---|---|
| `-50000` | Invalid listing price |
| `abc` | Unparseable value |
| `0` | Invalid under our positive-price policy |
| `12` | Possible placeholder or unusual transaction |
| `9999999` | Potential luxury property |
| `145000` | Plausible residential asking price |

A syntactically valid extreme value should trigger suspicion without automatically being replaced.

The earlier dataset investigation also demonstrated that statistical outlier detection alone misses some obvious anomalies.

### Recommendation

Use independent validation dimensions.

- **Validity** determines whether the value satisfies structural and domain constraints.
- **Completeness** determines whether required information is present.
- **Plausibility** determines whether a valid value deserves investigation.
- **Consistency** determines whether related records agree.

A reviewer may acknowledge a plausibility warning. A reviewer cannot approve a negative listing price without correcting it.

---

## 2.4 Exact normalized addresses do not always identify the same property

Consider:

| Record | Address |
|---|---|
| A | 123 Main Street Apt 1 |
| B | 123 Main St Apt 2 |
| C | 123 Main St |
| D | 123 MAIN ST UNIT 1 |

A simplistic normalizer might turn all four into `123 MAIN ST`.

That would incorrectly consolidate separate apartments.

A and D are potential matches. B is a distinct unit. C has insufficient unit information to establish whether it represents A, B or the entire building.

Additional counterexamples include:

- `100 N Main St` versus `100 S Main St`.
- `12 Main St` versus `12A Main St`.
- `123-125 Main St` versus `123 Main St`.
- Different properties sharing an unreliable supplied ID.
- Two legitimate listings for the same property at different times.

### Recommendation

Preserve all identity-bearing address components.

When a normalization rule cannot safely interpret an address, retain the information and require review where necessary.

False-positive consolidation represents a more serious business failure than an unresolved potential duplicate.

---

## 2.5 Duplicate matching is not always transitive

Consider three records with the same normalized street, city and state.

| Record | ZIP |
|---|---|
| A | 75236 |
| B | Missing |
| C | 75237 |

A permissive matching algorithm might determine:

- A matches B.
- B matches C.
- Therefore, A matches C.

That conclusion is unsafe.

The missing ZIP in B provides no evidence that A and C represent the same property.

### Recommendation

Evaluate compatibility across the entire candidate group.

If the group contains conflicting valid postal identifiers, it must not be automatically consolidated.

Missing information is an absence of evidence. It cannot establish agreement between conflicting records.

---

## 2.6 Majority agreement does not establish correctness

Consider:

| Source | Price |
|---|---:|
| Partner Feed | $147,000 |
| Agent Spreadsheet | $147,000 |
| County Records | $147,000 |
| Manual Entry | $159,000 |

The first three sources might originate from the same outdated upstream listing. The fourth might contain a genuine price update.

A majority vote may be helpful, but the sources are not necessarily independent.

### Recommendation

PropTrust may display:

> $147,000 is reported by three distinct sources. One source reports $159,000.

It must not silently declare the majority value correct.

Repeated records from a single source should count once when describing source agreement.

---

## 2.7 Listing dates create a material business ambiguity

This is the most significant change I recommend to my earlier proposal.

The supplied dataset contains **30 suspected duplicate groups, and all 30 contain differing listing dates**.

I previously suggested automatically retaining the latest listing date. On reconsideration, that introduces an unsupported assumption.

A listing date could represent:

- The original date a property entered the market.
- A relisting date.
- A separate listing event.
- A source-specific interpretation of the listing.
- A data entry error.

Choosing the newest listing date assumes that recency establishes authority. The dataset does not support that assumption.

### Options

| Policy | Advantage | Disadvantage |
|---|---|---|
| Choose the latest date | Simple and convenient | May misrepresent the original listing |
| Choose the earliest date | Preserves earliest observed listing | May refer to an obsolete listing |
| Require human review | Most conservative | Increases review workload |
| Export a date range instead | Preserves uncertainty | Changes the expected listing schema |

### Recommendation

Treat conflicting normalized listing dates as material conflicts.

The reviewer can select a date, enter a correction, or determine that the records represent separate listing events.

This means **we should expect all 30 observed candidate groups to require review for date disagreements under the proposed policy**, even when their other fields agree.

That is an acceptable outcome. We should not weaken correctness rules to produce a more impressive automatic-cleaning percentage.

Automatic consolidation remains supported and testable using compatible unseen data and synthetic test fixtures.

---

## 2.8 Human approval cannot establish that missing data exists

Suppose a property has no listing price.

A reviewer clicks Approve.

If the system marks the record as trusted, the approval has bypassed the minimum structural requirements for a usable listing.

Conversely, a property with missing bedrooms may still be useful for certain workflows.

### Recommendation

Separate required fields from optional fields.

- Missing required information prevents approval.
- Missing optional information may be explicitly acknowledged.
- Invalid values must be corrected or removed where the field is optional.
- Acknowledgment must never invent a replacement value.

This requires a precise definition of what “trusted” means.

For PropTrust, trusted means the record satisfies the documented export policy and has no unresolved decisions. It does not guarantee that the property has been independently verified in the real world.

---

## 2.9 An audit log can be complete while remaining misleading

An audit entry such as:

```text
Property updated by system.
```

is insufficient.

Likewise, recording only the canonical value does not reveal which sources supplied competing alternatives.

For example, a reviewer might resolve a conflict without changing the currently suggested value. That is still an important decision.

### Recommendation

Audit:

- Automatic transformations.
- Field-level corrections.
- Duplicate detection and consolidation.
- Source record associations.
- Conflict resolutions.
- Warning acknowledgments.
- Approvals and rejections.
- Decisions to keep records separate.

A no-change approval is a decision event. It should be recorded even though the field value remains unchanged.

---

## 2.10 A quality score can be manipulated unintentionally

Suppose an import contains 100 records.

- 60 are clean.
- 40 have unresolved problems.

Initial quality score:

\[
60/100 = 60\%
\]

If all 40 problematic records are rejected and removed from the denominator, the quality score becomes:

\[
60/60 = 100\%
\]

The data has not improved. The system has excluded the problematic records.

A similar distortion happens if duplicate consolidation reduces the denominator during processing.

### Recommendation

Preserve the original input count as the denominator for input quality measurements.

Report export readiness, rejection rates and duplicate consolidation separately.

---

# 3. Final proposed business rules

The following rule definitions are intended to serve as the implementation specification.

# BR-01 — Import integrity and immutability

### Rules

1. Every accepted CSV upload creates a distinct import batch.
2. Each batch receives an internally generated primary key.
3. Each original source record receives an internally generated primary key.
4. The supplied `record_id` and `id` are external identifiers.
5. Neither external identifier is assumed to be globally unique.
6. Raw source fields remain unchanged after ingestion.
7. Original source lineage is retained throughout processing.
8. Every import stores its processing rules version and reference timestamp.
9. Original file contents and checksum are retained.
10. Repeated file uploads generate a warning and require explicit confirmation before creating another batch.

### File-level rejection conditions

- Empty file.
- Unreadable or unsupported encoding.
- Missing required headers.
- Duplicate or ambiguous headers.
- Structurally malformed CSV that prevents reliable row interpretation.
- Upload exceeds configured limits.

### Proposed input contract

| Header classification | Fields |
|---|---|
| Required CSV headers | `address`, `city`, `state`, `list_price`, `sqft`, `property_type`, `source` |
| Supported additional headers | All other supplied dataset fields |
| Unknown headers | Preserve in raw data and report that they were not processed |

A missing required header is a file-level problem. A missing required value within an otherwise valid row is a record-level problem.

This distinction allows partially defective datasets to be investigated.

---

# BR-02 — Deterministic normalization

### Approved automatic transformations

| Rule ID | Transformation | Example |
|---|---|---|
| N01 | Trim surrounding whitespace | ` Dallas ` → `Dallas` |
| N02 | Normalize repeated internal whitespace | `Fort  Worth` → `Fort Worth` |
| N03 | Standardize recognized city casing | `ATLANTA` → `Atlanta` |
| N04 | Apply documented city aliases | `Ft Worth` → `Fort Worth` |
| N05 | Normalize state abbreviations | `tx` → `TX` |
| N06 | Normalize recognized address suffixes | `Street` → `St` |
| N07 | Parse supported USD representations | `$144,000.0` → `144000.00` |
| N08 | Parse recognized area representations | `2,630 sqft` → `2630` |
| N09 | Normalize supported dates | `17-11-2026` → `2026-11-17` |
| N10 | Normalize known source labels for display | `county_records` → `County Records` |
| N11 | Represent empty processed fields as null | Empty string → null |

### Constraints

- Recognize the complete input format before transforming it.
- Preserve original field values.
- Preserve address numbers, directionals and unit identifiers.
- Never remove arbitrary nonnumeric characters to force numeric conversion.
- Use a versioned alias dictionary.
- Do not silently perform speculative spelling corrections.
- Do not collapse distinct source labels into one organization without an explicit mapping.
- Do not log transformations that leave a value unchanged.

### Examples of prohibited automatic transformations

| Input | Prohibited behavior |
|---|---|
| `12abc34` | Convert to `1234` |
| `6414` | Guess ZIP `06414` |
| Missing beds | Replace with `0` |
| `$12` | Replace with average price |
| `123 Main St Apt 4` | Remove apartment number |
| Unknown city | Guess the closest spelling |

---

# BR-03 — Date interpretation

### Supported input formats

| Input pattern | Interpretation |
|---|---|
| `YYYY-MM-DD` | Year-month-day |
| `YYYY/MM/DD` | Year-month-day |
| `DD-MM-YYYY` | Day-month-year |
| `M/D/YYYY` | Month-day-year |

The year-last conventions are explicit assumptions supported by the observed data.

### Additional safeguards

- Strictly validate calendar dates.
- Do not silently reverse day and month to rescue an invalid date.
- Record the original date representation and parsing convention.
- Flag year-last dates that can produce two different valid calendar dates when the source convention has not been established.
- Treat ISO dates as already normalized.
- Never automatically select a winning date when normalized source dates disagree.

For the MVP, I recommend displaying the proposed date conventions on the upload form and requiring the importer to confirm them. This allows ambiguous dates to be interpreted consistently without creating dozens of unnecessary review items.

---

# BR-04 — Validation and severity classification

## Severity definitions

| Severity | Meaning | Can reviewer acknowledge without correction? | Blocks export while unresolved? |
|---|---|---|---|
| `ERROR` | Structurally invalid or required information missing | No | Yes |
| `WARNING` | Plausibility concern or optional information missing | Yes, with reason | Yes |
| `CONFLICT` | Competing values or uncertain identity | Requires explicit resolution | Yes |
| `INFO` | Completed safe transformation | Not needed | No |

## Proposed validation rules

| Field | Error condition | Warning condition |
|---|---|---|
| Address | Missing or unusable | Identity components unclear |
| City | Missing | Unrecognized spelling variation when detected |
| State | Missing or invalid US abbreviation | — |
| ZIP | Malformed nonempty ZIP | Missing ZIP |
| Property type | Missing | Unrecognized nonempty category |
| Bedrooms | Negative or noninteger | Missing or unusually high |
| Bathrooms | Negative or unparseable | Missing or unusually high |
| Square footage | Missing, noninteger or nonpositive | Below 300 or above 10,000 |
| Listing price | Missing, unparseable or nonpositive | Below $10,000 or above $2,000,000 |
| Year built | Noninteger or nonpositive | Before 1800 or after reference year + 1 |
| Lot size | Nonpositive or noninteger when supplied | — |
| ARV estimate | Negative or unparseable | — |
| Repair estimate | Negative or unparseable | — |
| Monthly rent estimate | Negative or unparseable | — |
| Days listed | Negative or noninteger | — |
| Listing status | — | Missing or unrecognized |
| Listing date | Invalid calendar date or unsupported format | Missing or unresolved date convention |
| Source | Missing | — |

For explicit implementation thresholds, I propose bedrooms above 15 and bathrooms above 15 as warnings.

These numeric boundaries are MVP assumptions for residential data. They must be documented and centralized in configuration.

### Optional invalid fields

An optional field containing invalid data cannot be approved unchanged.

The reviewer may:

1. Correct the value.
2. Explicitly remove the invalid processed value.
3. Acknowledge the resulting missing-value warning, if applicable.

The original invalid source value remains preserved.

This prevents malformed data from appearing in trusted exports while avoiding unnecessary rejection of an otherwise usable property.

---

# BR-05 — Property identity

## Identity components

The matching process uses:

```text
House number
+ Street name
+ Directional components
+ Street suffix
+ Unit identifier, when present
+ City
+ State
```

ZIP information provides additional corroboration.

### Matching outcomes

| Outcome | Interpretation |
|---|---|
| `DISTINCT` | Evidence establishes different properties |
| `POSSIBLE_MATCH` | Similar identity with insufficient or conflicting evidence |
| `CONFIRMED_MATCH` | Conservative identity conditions are satisfied automatically or confirmed by a reviewer |

### Automatic identity requirements

All conditions must hold:

1. Addresses have nonempty, interpretable house numbers and street names.
2. Normalized street identity matches exactly.
3. City and state match.
4. Unit identifiers match when present.
5. No contradictory directional components exist.
6. No valid five-digit ZIP bases conflict.
7. At least one valid ZIP is available within the group for automatic consolidation.
8. No unresolved ambiguity exists concerning separate units or listing identity.

If both records lack a ZIP, the group may still be identified as a candidate match, but it requires review before consolidation.

### Explicitly excluded identity evidence

These fields cannot independently establish a property match:

- External property ID.
- Listing price.
- Bedrooms.
- Bathrooms.
- Square footage.
- Source name.
- Street similarity score.

### Important limitation

Exact address matching without unit identifiers cannot guarantee that two records refer to the same unit in a multi-unit building.

If another record in the candidate group supplies unit information that is missing elsewhere, automatic consolidation is prohibited.

---

# BR-06 — Duplicate consolidation

A duplicate candidate is not automatically a redundant record.

## Field classification

| Classification | Fields |
|---|---|
| Identity | Address, city, state, unit, ZIP |
| Physical attributes | Property type, beds, baths, sqft, year built, lot sqft |
| Financial attributes | List price, ARV estimate, repair estimate, monthly rent estimate |
| Listing attributes | Listed date, status, days listed |
| Provenance | Source, external IDs, original row number |

Disagreements in provenance fields are expected and do not prevent consolidation.

Differences in substantive business fields require evaluation.

## Automatic consolidation decision table

| Identity established | Substantive values conflict | Missing or invalid values | Action |
|---|---|---|---|
| Yes | No | None | Automatically consolidate |
| Yes | No | Missing values with unanimous valid alternatives | Consolidate and fill with provenance |
| Yes | No | Unresolved required missing values | Retain for review |
| Yes | Yes | Any | Human review |
| Uncertain | Any | Any | Human identity review |
| No | Any | Any | Keep separate |

### Additional conditions

- Compare normalized values rather than raw formatting.
- Missing values do not count as competing assertions.
- An invalid value must remain visible as a finding.
- The system must not silently discard an invalid or suspicious competing assertion to manufacture agreement.
- A consolidated property containing unresolved warnings remains in review.
- Every contributing raw record remains linked to the canonical property.
- Automatic consolidation never deletes a raw record.

### Example

| Field | Record A | Record B | Result |
|---|---|---|---|
| Address | 123 Main Street | 123 Main St | Equivalent |
| Price | `$145,000.00` | `145000` | Equivalent |
| Beds | 3 | Missing | 3, with provenance |
| Baths | 2 | 2 | Equivalent |
| Listed date | `2026-01-20` | `1/20/2026` | Equivalent under confirmed date rules |
| Source | Partner Feed | County Records | Preserve both |

Assuming all remaining fields agree and identity is established, automatic consolidation is permitted.

---

# BR-07 — Conflict resolution

A material conflict exists when two nonmissing, normalized assertions for the same substantive field disagree.

## Resolution policy

| Situation | System behavior |
|---|---|
| Equivalent formatted values | Normalize and retain provenance |
| One missing value and one agreed valid value | Fill after identity confirmation |
| Multiple valid prices | Require explicit selection or correction |
| Multiple valid square footage values | Require explicit selection or correction |
| Different listing dates | Require explicit resolution |
| Different property types | Require explicit resolution |
| Different valid ZIPs | Require identity review |
| Different estimate values | Preserve alternatives and require resolution |
| Unsupported or invalid competing value | Flag and retain for review |

### Available reviewer actions

1. Select an existing source value.
2. Enter a different corrected value.
3. Keep records separate.
4. Confirm consolidation.
5. Reject a source record from the canonical result.
6. Reject the entire candidate property.

Every resolution must record a reason. A short structured reason is sufficient for routine decisions.

The application may display source agreement counts, but it must not preselect an unsupported winner for a material conflict.

---

# BR-08 — Review lifecycle

I recommend separating property review status from issue resolution status.

## Property status

| Status | Definition |
|---|---|
| `READY` | Passed automated rules with no unresolved issues |
| `NEEDS_REVIEW` | Contains unresolved errors, warnings or conflicts |
| `APPROVED` | Human reviewer completed all required decisions |
| `REJECTED` | Explicitly excluded |
| `MERGED` | Superseded by a consolidated property |

## Issue status

| Status | Definition |
|---|---|
| `OPEN` | Unresolved issue |
| `AUTO_FIXED` | Resolved through a deterministic automated rule |
| `RESOLVED` | Corrected or explicitly resolved by reviewer |
| `ACKNOWLEDGED` | Reviewer accepted a permitted warning |
| `EXCLUDED` | Associated data was explicitly rejected or excluded |

## Permitted transitions

| Current state | Action | Result |
|---|---|---|
| Imported | Pass all rules | `READY` |
| Imported | Detect unresolved issue | `NEEDS_REVIEW` |
| Needs review | Edit | Revalidate and remain in review pending approval |
| Needs review | Resolve all issues and approve | `APPROVED` |
| Needs review | Reject | `REJECTED` |
| Ready or approved | Edit substantive fields | Revalidate and require renewed approval |
| Active candidate | Confirm consolidation | Canonical result plus `MERGED` members |
| Rejected | Reopen with reason | `NEEDS_REVIEW` |

### Critical constraints

- Approval is an explicit action.
- Saving an edit does not implicitly approve the record.
- Previously acknowledged warnings must be reconsidered when their underlying values change.
- Editing a property identity field must trigger duplicate reevaluation.
- Merged records cannot be exported independently.

---

# BR-09 — Auditability and provenance

Every automated modification and human decision must generate an append-only audit event.

## Required audit fields

| Field | Purpose |
|---|---|
| Event ID | Unique event reference |
| Import ID | Processing context |
| Property ID | Affected canonical property |
| Source record IDs | Original contributing records |
| Actor type | System or human |
| Actor identifier | System identifier or reviewer session |
| Action | Type of modification or decision |
| Field name | Affected field, where applicable |
| Original value | Value before the action |
| Revised value | Value after the action |
| Rule ID | Automated rule applied |
| Rule version | Reproducible processing version |
| Reason | Human-readable explanation |
| Timestamp | Server-generated UTC time |

### Example audit event

| Attribute | Illustrative value |
|---|---|
| Action | `RESOLVE_PRICE_CONFLICT` |
| Source records | R0001, R0051, R0127, R0128 |
| Original alternatives | $147,000 and $1,200 |
| Selected value | $147,000 |
| Actor | Demo reviewer |
| Reason | Selected value corroborated by three sources |
| Timestamp | Generated when decision occurs |

For field selections, provenance must identify which records supported the selected value.

For human-entered corrections, provenance must identify that the value was manually entered.

### Atomicity requirement

The business modification and its audit event must be committed in the same database transaction.

If audit logging fails, the modification must also fail.

---

# BR-10 — Trusted-data export

Export eligibility should be implemented through one centralized business rule shared by the dashboard and CSV exporter.

## Eligibility conditions

A canonical property is exportable only when all of the following hold:

- Its import completed successfully.
- Its status is `READY` or `APPROVED`.
- Required fields are present.
- No current field contains a blocking invalid value.
- No unresolved errors remain.
- No unresolved warnings remain.
- No unresolved conflicts remain.
- Its duplicate identity decision is complete.
- It has at least one contributing source record.
- It has not been merged into another property.
- It has not been rejected.

### Export decision table

| Scenario | Exportable |
|---|---|
| Passed all automatic rules | Yes |
| Missing beds with documented acknowledgment | Yes |
| Extreme price explicitly approved | Yes |
| Missing listing price | No |
| Negative listing price despite approval attempt | No |
| Competing unselected prices | No |
| Unconfirmed duplicate candidate | No |
| Rejected property | No |
| Superseded merged property | No |
| Failed import | No |

### Export safeguards

- Apply eligibility rules server-side.
- Export only the selected import.
- Produce one row per active canonical property.
- Serialize dates using ISO format.
- Preserve postal-code strings.
- Serialize money consistently.
- Include contributing source references.
- Protect spreadsheet users from executable formula-like input.
- Show excluded property counts and reasons before download.

A manipulated browser request must not bypass these conditions.

---

# BR-11 — Import isolation and failure recovery

## Import lifecycle

```text
RECEIVED
    │
    ▼
VALIDATING
    │
    ▼
PROCESSING ───────────► FAILED
    │
    ▼
COMPLETED
```

Validation failures may also transition directly to `FAILED`.

### Transaction policy

1. Create the import metadata and preserve the original file.
2. Validate the file structure.
3. Process raw records, normalized properties, issues and audit events within an isolated transaction.
4. Commit the completed batch only when processing succeeds.
5. Roll back incomplete processing on failure.
6. Record failure details in a separate transaction.

### Additional invariants

- Queries for properties, findings and exports must be scoped to the selected import.
- Previously completed batches cannot be overwritten by a subsequent upload.
- Cross-import deduplication is outside MVP scope.
- Failed imports cannot appear as completed imports.
- Failed batches cannot contribute to quality metrics or trusted exports.
- Repeated uploads must not transfer previous reviewer decisions automatically.

### Concurrent review safeguard

Two reviewers may open the same property simultaneously.

If one reviewer approves the record while another edits an outdated version, the second update could overwrite the first decision.

I recommend a simple integer `version` column on canonical properties.

A stale update should be rejected with a message asking the reviewer to reload the current record.

This is a relatively small implementation cost for meaningful protection against lost decisions.

---

# 4. BR-12 — Data quality metrics

This section requires particular precision because several different populations exist simultaneously.

## 4.1 Definitions

| Symbol | Definition |
|---|---|
| \(N\) | Total raw records in a completed import |
| \(A_t\) | Distinct raw records affected by a quality issue at stage \(t\) |
| \(F_t\) | Individual quality findings at stage \(t\) |
| \(D_t\) | Unresolved duplicate candidate groups at stage \(t\) |
| \(C_t\) | Active canonical property candidates, excluding merged members but including rejected candidates |
| \(E_t\) | Exportable canonical properties |
| \(R_t\) | Rejected canonical properties |
| \(P_t\) | Canonical properties requiring review |
| \(X_t\) | Raw source records explicitly excluded or rejected |

A single raw record can contribute multiple findings.

A duplicate group can contain multiple raw records.

A canonical property can represent multiple source records.

These units must remain distinguishable throughout the application.

## 4.2 Measurement stages

| Stage | Meaning |
|---|---|
| Before cleaning | Defects detected in the original input through a read-only analysis pass |
| After automatic cleaning | Remaining issues following deterministic transformations and consolidation |
| After human review | Current state following human decisions |

The initial measurement can use normalized comparison keys internally to discover duplicates without modifying the raw input.

Otherwise, the system might misleadingly report newly discovered duplicate issues as problems introduced by normalization.

Initial and post-automatic measurements must remain historical snapshots.

---

## 4.3 Metric A — Input quality score

\[
\text{Input Quality}_t =
\frac{N - |A_t \cup X_t|}{N}
\times 100
\]

Here, \(A_t\) and \(X_t\) represent sets of affected and excluded raw record identifiers.

A rejected record cannot disappear from the denominator or be counted as successfully cleaned.

### Counting policy

- Each raw record is counted at most once.
- Initial normalization defects count as issues before correction.
- Automatically resolved issues no longer count as unresolved.
- Confirmed duplicate consolidation resolves the associated duplicate identity issue.
- A reviewer-acknowledged warning is considered resolved for workflow quality.
- Rejected source rows remain excluded from the numerator.
- Group-level unresolved identity issues affect all relevant group members.
- Conflicting values are attributed to the source rows participating in that conflict.

The interface should describe this as **the percentage of input records passing the current quality policy**.

It is not an independent measurement of factual accuracy.

---

## 4.4 Metric B — Finding count

\[
\text{Findings}_t = F_t
\]

This counts individual quality issues.

### Example

| Record | Findings |
|---|---|
| R001 | Missing ZIP, missing beds, invalid price |
| R002 | Missing baths |
| R003 | No findings |

Results:

- Total records = 3.
- Affected records = 2.
- Individual findings = 4.
- Input quality = 33.3%.

The dashboard should display both affected records and individual findings.

A group-level duplicate finding is stored once per candidate group, with links to the affected records.

---

## 4.5 Metric C — Export readiness

\[
\text{Export Readiness}_t =
\frac{E_t}{C_t}
\times 100
\]

Rejected canonical candidates remain in the denominator so that rejecting a difficult property does not improve readiness.

Merged members are excluded because they no longer represent independent canonical candidates.

If the denominator is zero, display **N/A**.

This metric must state that its denominator can change as duplicate identities are resolved.

---

## 4.6 Metric D — Review workload

Display separate counts for:

- Pending property review items.
- Pending duplicate groups.
- Open individual findings.
- Affected raw records.

These counts must not be added together as though they represented independent tasks.

For example, one candidate property might have three unresolved findings and four contributing raw records while requiring only one review action.

---

## 4.7 Metric E — Automatic resolution rate

\[
\text{Automatic Resolution Rate} =
\frac{\text{Initial findings resolved automatically}}
{\text{Total initial actionable findings}}
\times 100
\]

The numerator includes only original findings resolved through approved automation.

Newly discovered issues should be reported separately.

A record with three successful corrections and one unresolved issue contributes three automatic resolutions while remaining in the review queue.

---

## 4.8 Metric F — Source quality

\[
\text{Source Quality}_s =
\frac{\text{Source rows without attributable input defects}}
{\text{Total input rows from source }s}
\times 100
\]

For the MVP, I recommend reporting this using the original input snapshot.

Cross-source disagreements should be reported separately from source-specific formatting, completeness and validity defects.

We cannot establish which source was wrong merely because two sources disagreed.

---

# 5. Revised database design implications

The previous six-table design remains a reasonable starting point. I recommend several small changes.

| Table | Required refinement |
|---|---|
| `imports` | Add original file bytes, checksum, reference timestamp, parser settings, rules version and immutable metric snapshots |
| `raw_records` | Enforce insert-only behavior and uniqueness of import plus row number |
| `properties` | Add review status, version number and optional merged-into reference |
| `property_sources` | Preserve membership, contribution status and association reasons |
| `issues` | Support severity, resolution status, rule identifiers, stage information and structured alternatives |
| `audit_events` | Include actor identifiers, source lineage, previous and revised values, reasons and rule versions |

I also recommend one additional small relationship table.

### `issue_records`

| Column | Purpose |
|---|---|
| `issue_id` | Associated finding |
| `raw_record_id` | Affected original record |

This supports many-to-many relationships between findings and raw records.

For example:

```text
PRICE_CONFLICT
    ├── R0001
    ├── R0051
    ├── R0127
    └── R0128
```

That represents one price-conflict finding affecting four source records.

This additional table makes accurate quality metrics considerably easier to compute and verify.

The resulting design has seven tables and remains manageable within the assessment scope.

---

# 6. Acceptance criteria

The following criteria define when the implementation is complete. They are proposed tests and have not yet been executed.

## A. Import and immutability

| ID | Given / When | Expected result |
|---|---|---|
| AC-01 | Upload the supplied CSV | Exactly 187 raw records are preserved |
| AC-02 | Normalize a formatted price | Original raw price remains unchanged |
| AC-03 | Edit and approve a property | Original raw records remain unchanged |
| AC-04 | Upload duplicate external IDs | Records are preserved independently |
| AC-05 | Upload an incompatible CSV | Clear failure message with no completed partial dataset |
| AC-06 | Upload the same file twice | Duplicate upload warning appears |
| AC-07 | Attempt to update a raw record through the application | Modification is prohibited |

## B. Normalization

| ID | Given / When | Expected result |
|---|---|---|
| AC-08 | Normalize ` Dallas ` | `Dallas` |
| AC-09 | Normalize `$144,000.0` | Decimal `144000.00` |
| AC-10 | Normalize `2,630 sqft` | Integer `2630` |
| AC-11 | Normalize `01234` | Leading zero remains intact |
| AC-12 | Normalize `17-11-2026` | `2026-11-17` |
| AC-13 | Normalize invalid date `2026-02-30` | Validation error |
| AC-14 | Normalize `12abc34` as price | Validation error |
| AC-15 | Apply normalization twice | Identical normalized output |
| AC-16 | Process unchanged normalized values | No redundant modification events |
| AC-17 | Encounter ambiguous year-last dates without confirmed convention | Require date convention resolution |

## C. Validation

| ID | Given / When | Expected result |
|---|---|---|
| AC-18 | Price is `-5000` | Blocking error |
| AC-19 | Price is `$12` | Warning with original numeric value preserved |
| AC-20 | Price is `$9,999,999` | Warning with original numeric value preserved |
| AC-21 | Price is exactly `$10,000` | No lower-bound warning |
| AC-22 | Square footage is `120` | Warning |
| AC-23 | Square footage is missing | Blocking error |
| AC-24 | Bedrooms are missing | Warning, processed value remains null |
| AC-25 | Bathrooms are `1.5` | Valid fractional value |
| AC-26 | ZIP is `75236-9363` | Valid ZIP+4 retained |
| AC-27 | ZIP is `6414` | Invalid ZIP, no inferred digit |
| AC-28 | ZIP is missing | Acknowledgment permitted |
| AC-29 | Reviewer attempts to approve a negative price | Approval prevented |

## D. Duplicate detection and consolidation

| ID | Given / When | Expected result |
|---|---|---|
| AC-30 | `123 Main Street` and `123 MAIN ST` with compatible location | Candidate match |
| AC-31 | `123 Main St` and `124 Main St` | Distinct properties |
| AC-32 | Unit 1 and Unit 2 | Distinct properties |
| AC-33 | Unit 1 and missing unit identifier | No automatic consolidation |
| AC-34 | North Main and South Main | Distinct properties |
| AC-35 | Matching price with different addresses | Distinct properties |
| AC-36 | Same external property ID with different addresses | Distinct properties |
| AC-37 | Different external IDs with identical complete identity and compatible fields | Consolidation permitted |
| AC-38 | Confirmed identity with equivalent formatted prices | No price conflict |
| AC-39 | Confirmed identity with different valid prices | Human review required |
| AC-40 | Confirmed identity with conflicting dates | Human review required |
| AC-41 | Compatible identity and unanimous nonmissing bedrooms | Missing bedrooms filled with provenance |
| AC-42 | ZIP values `75236`, missing, `75237` | No automatic three-way consolidation |
| AC-43 | Two fully compatible duplicate records | One canonical property, two preserved source rows |
| AC-44 | Reviewer marks candidates separate | Independent canonical properties remain available |

## E. Conflict resolution and auditability

| ID | Given / When | Expected result |
|---|---|---|
| AC-45 | Three sources agree and one disagrees | Agreement displayed, human selection required |
| AC-46 | One source supplies repeated identical rows | It does not gain multiple source votes |
| AC-47 | Reviewer selects an alternative price | Selected value, competing values and provenance retained |
| AC-48 | Reviewer enters a custom correction | Manual origin and reason recorded |
| AC-49 | Reviewer acknowledges an extreme value | Approval event recorded without changing the field |
| AC-50 | Reviewer rejects a property | Reason and status transition recorded |
| AC-51 | Audit persistence fails | Associated business modification rolls back |
| AC-52 | Two reviewers submit different versions | Stale update prevented |
| AC-53 | Reviewer changes an approved identity field | Identity reevaluated and previous approval invalidated |

## F. Trusted export

| ID | Given / When | Expected result |
|---|---|---|
| AC-54 | Export a completed import | Only eligible canonical properties appear |
| AC-55 | Property has unresolved warning | Excluded |
| AC-56 | Property has blocking error | Excluded |
| AC-57 | Property rejected | Excluded |
| AC-58 | Property merged into another | No independent exported row |
| AC-59 | Suspicious price acknowledged with reason | Eligible if all remaining requirements pass |
| AC-60 | Request export directly with manipulated parameters | Eligibility checks still apply |
| AC-61 | Text field contains spreadsheet formula syntax | CSV output neutralizes executable text |
| AC-62 | Export contains multiple source contributions | Corresponding source references are preserved |

## G. Isolation and metrics

| ID | Given / When | Expected result |
|---|---|---|
| AC-63 | Import A succeeds and Import B fails | Import A remains unchanged |
| AC-64 | Two imports share external identifiers | Their properties and decisions remain isolated |
| AC-65 | Processing fails halfway | No partial completed dataset exists |
| AC-66 | Refresh or redeploy application | Completed imports and review decisions persist |
| AC-67 | One record has three defects | One affected record and three findings |
| AC-68 | Four records share one duplicate group | One group and four affected records |
| AC-69 | Reject a defective record | Original input quality denominator remains unchanged |
| AC-70 | Consolidate duplicate rows | Original raw record count remains unchanged |
| AC-71 | Resolve a previously open issue | Current metrics update and historical snapshots remain unchanged |
| AC-72 | Metric denominator is zero | Display N/A without an arithmetic failure |

These 72 acceptance criteria do not require 72 separate test functions. Many can be implemented efficiently through parameterized pytest tests.

---

# 7. Dataset-specific regression benchmarks

We should maintain a small set of regression checks derived from the actual supplied dataset.

These are validation benchmarks, not hardcoded application behavior.

| Benchmark | Expected observed result |
|---|---:|
| Raw records | 187 |
| Schema columns | 20 |
| Distinct sources | 5 |
| Unique record IDs | 187 |
| Distinct supplied property IDs | 91 |
| Missing ZIP | 12 |
| Four-digit ZIP | 15 |
| ZIP+4 | 5 |
| Missing bedrooms | 20 |
| Missing bathrooms | 21 |
| Missing sqft | 6 |
| Total blank cells | 59 |
| Records containing blanks | 54 |
| Formatted currency fields | 12 |
| Formatted sqft fields | 5 |
| Extreme listing price records under proposed thresholds | 10 |
| Extreme sqft records under proposed thresholds | 10 |
| Records with either numeric extreme | 19 |
| Candidate duplicate groups under the original normalized location rule | 30 |
| Records involved in those groups | 97 |
| Groups containing price conflicts | 8 |
| Groups containing sqft conflicts | 5 |
| Groups containing listing date conflicts | 30 |

The final automatic consolidation count, review workload, quality scores and exportable property count must be determined by the implemented rules.

We should avoid treating the candidate count of 120 as a guaranteed final trusted property count.

---

# 8. Additional scope and engineering assumptions

To keep the implementation achievable within 4–6 focused hours, I recommend explicitly adopting these boundaries.

| Decision | MVP assumption |
|---|---|
| Geography | US residential property listings |
| Currency | USD |
| Area measurement | Square feet |
| Input | UTF-8 CSV, including UTF-8 BOM support |
| Processing | Synchronous for bounded uploads |
| Maximum upload | 5 MB |
| Maximum records | 5,000 |
| Duplicate scope | Within a single import |
| Canonical entity | One property snapshot per confirmed identity unless reviewer separates listing events |
| Address verification | Syntactic normalization without external geographic verification |
| Date convention | Importer confirms documented parsing conventions |
| Source reliability | No assumed ranking |
| Authentication | Anonymous synthetic-data demo with reviewer session identifiers |
| Privacy | Synthetic data only |
| Audit protection | Append-only application behavior and database safeguards |
| Configuration | Versioned Python rules and constants |
| Historical metrics | Immutable stage summaries plus current-state computation |
| Review concurrency | Optimistic version checks |
| Deployment | One FastAPI service and persistent PostgreSQL |

Because the application is publicly accessible, I also recommend isolating demo workspaces by anonymous browser session. This prevents one evaluator's review actions from unintentionally changing another evaluator's imported dataset.

This provides practical demo isolation without introducing user registration or a login wall. It does not provide verified individual identity.

---

# 9. Revised implementation priorities

The proposed business rules introduce additional work. To preserve the original timeline, I would prioritize them as follows.

### P0 — Required for correctness and submission

- Immutable raw records.
- Import isolation.
- Deterministic and idempotent normalization.
- Strict validation with severity levels.
- Conservative property identity matching.
- Material conflict detection.
- Persistent human review.
- Field-level audit history.
- Trusted export eligibility.
- Accurate before-and-after metrics.
- Core tests.
- Responsive UI and deployment.
- Submission documentation.

### P1 — Include after P0 is stable

- Source quality breakdown.
- Side-by-side comparison improvements.
- Repeated file detection and confirmation.
- Stale review protection.
- Original file download.
- Additional audit filtering.

### Deferred

- Machine-learning duplicate detection.
- Automated external address verification.
- Configurable rule builder.
- Cross-import master property database.
- Full historical listing reconstruction.
- Production authentication and role-based authorization.
- Import rollback and restoration.
- Historical trend visualizations.

---

# 10. Recommended final engineering decisions

The following are the most consequential refinements to the original design.

| Decision | Final recommendation |
|---|---|
| Raw data | Immutable raw rows plus original file preservation |
| Normalization | Pure, deterministic, idempotent and versioned |
| Invalid data | Cannot be approved unchanged |
| Suspicious data | May be explicitly acknowledged with a reason |
| Duplicate identity | Conservative normalized location matching with unit safeguards |
| Automatic consolidation | Only when identity is sufficient and substantive assertions are compatible |
| Missing values | Recover only through confirmed, unanimous evidence |
| Source conflicts | Preserve alternatives and require human decisions |
| Listing dates | Resolve competing normalized dates through review |
| Source precedence | No unsupported automatic ranking |
| Audit | Atomic, append-only events with field-level provenance |
| Export | Centralized eligibility policy enforced server-side |
| Import isolation | Independent, transactional batches |
| Metrics | Explicit populations, fixed input denominators and separate finding counts |
| Rejection | Exclusion cannot artificially improve input quality |
| Testing | Dataset regression checks plus synthetic counterexamples |

## Final assessment

I recommend approving these rules as the baseline specification.

The most meaningful product decision is our willingness to leave uncertain records unresolved. PropTrust should be able to explain why a record is trusted, why another is excluded, and what evidence a reviewer considered.

That is a stronger demonstration of data engineering judgment than maximizing the number of automatically cleaned records.

**No repository modifications have been made. No application code has been written. Implementation remains on hold pending your approval.**

---

## Candidate · 2026-12-28 02:52:16 UTC

Proceed with implementation of PropTrust, following the\
approved architecture and business rules.\
\
PRODUCT OBJECTIVE\
\
Build a working property data quality web application that\
allows a reviewer to import messy data, understand its\
quality problems, resolve uncertain records, inspect the\
audit history, and export a trustworthy dataset.\
\
TECHNICAL REQUIREMENTS\
\
\- Python and FastAPI backend\
\- PostgreSQL persistent database\
\- SQLAlchemy ORM\
\- Pydantic validation where appropriate\
\- Jinja2, HTML, CSS, and JavaScript frontend\
\- Pandas or the standard CSV library for ingestion\
\- pytest for automated tests\
\- Environment-based application configuration\
\- A single deployable application\
\
Avoid unnecessary infrastructure, dependencies, and\
microservices.\
\
Implement in the following phases. Complete and verify\
each phase before proceeding to the next.\
\
PHASE 1: FOUNDATION\
\
\- Create the application structure and database models.\
\- Implement environment-based configuration.\
\- Include .env.example and .gitignore.\
\- Create reliable database initialization or migrations.\
\- Preserve the supplied seed datasets without hand-editing\
&#x20; individual source records.\
\- Add an application health endpoint.\
\
PHASE 2: CSV INGESTION\
\
\- Provide a working CSV upload interface.\
\- Allow the user to load the supplied synthetic dataset.\
\- Validate required headers and handle malformed files.\
\- Preserve every original row with its import batch\
&#x20; identifier and source metadata.\
\- Process compatible unseen CSV files using the same\
&#x20; rules, without relying on specific seed record IDs.\
\- Use appropriate file size limits.\
\- Store import results in PostgreSQL.\
\
PHASE 3: DATA QUALITY ENGINE\
\
Implement modular, independently testable functions for:\
\
\- Whitespace and casing normalization\
\- Known city and address abbreviation normalization\
\- Missing-value detection\
\- Numeric data type validation\
\- Price and square-footage plausibility checks\
\- ZIP code format validation\
\- Unambiguous date parsing\
\- Property identity matching\
\- Duplicate detection\
\- Conflicting field detection\
\
Preserve ZIP codes as strings to retain leading zeros.\
\
Do not guess missing values or silently interpret ambiguous\
dates. Clearly document which thresholds are configurable\
assumptions and which checks represent hard validation rules.\
\
Classify results as:\
\
\- Ready: validated or safely corrected.\
\- Needs review: uncertain, incomplete, or conflicting.\
\- Rejected: explicitly rejected by a human reviewer.\
\
Only records satisfying mandatory export validation rules\
may be marked ready.\
\
PHASE 4: RECONCILIATION AND AUDITABILITY\
\
\- Create explainable duplicate groups.\
\- Automatically consolidate sufficiently certain,\
&#x20; non-conflicting duplicates.\
\- Escalate ambiguous matches and material conflicting\
&#x20; values to the review queue.\
\- Preserve provenance and original field values.\
\- Support human approval, editing, and rejection.\
\- Revalidate edited records before allowing approval.\
\- Require a reason for overrides and rejection.\
\- Persist every decision with an audit event.\
\
PHASE 5: USER INTERFACE\
\
Build a modern, responsive business application with:\
\
1\. Import overview\
&#x20;  \- CSV upload\
&#x20;  \- Import history\
&#x20;  \- Imported record count\
&#x20;  \- Ready records\
&#x20;  \- Records requiring review\
&#x20;  \- Detected duplicate groups\
&#x20;  \- Issue counts before and after automated processing\
\
2\. Review queue\
&#x20;  \- Search and issue-type filters\
&#x20;  \- Severity and issue explanations\
&#x20;  \- Original versus normalized values\
&#x20;  \- Side-by-side duplicate comparison\
&#x20;  \- Approve, edit, and reject actions\
\
3\. Clean records\
&#x20;  \- Searchable property table\
&#x20;  \- Data source and lineage indicators\
&#x20;  \- Record-level audit history\
&#x20;  \- Export validated data to CSV\
\
Use a professional slate, white, and teal design with clear\
typography and strong information hierarchy.\
\
The initial workflow should be understandable within\
30 seconds. Ensure all primary actions are usable on\
mobile screens.\
\
All dashboard metrics must be derived from actual\
processing results. Do not use hardcoded statistics,\
placeholder controls, or simulated functionality.\
\
PHASE 6: TESTING\
\
Implement and execute tests covering:\
\
\- Valid input remains valid\
\- Safe normalization is idempotent\
\- Missing ZIP codes\
\- Invalid numeric values\
\- Suspicious but potentially valid values\
\- Invalid and ambiguous dates\
\- Leading zeros in ZIP codes\
\- Equivalent normalized addresses\
\- Different apartment or unit identifiers\
\- Exact duplicate consolidation\
\- Conflicting duplicate values\
\- Human approval after correction\
\- Rejection and unresolved-record export exclusion\
\- Malformed import handling\
\- Persistence of review decisions\
\
Use independently constructed synthetic test fixtures,\
not only the supplied seed file.\
\
PHASE 7: DOCUMENTATION\
\
Create a README containing:\
\
\- Business problem and target users\
\- Product functionality\
\- Architectural overview\
\- Local setup instructions\
\- Database and environment configuration\
\- Data cleaning and deduplication rules\
\- Data quality metric definitions\
\- Testing instructions\
\- Deployment instructions\
\- Known limitations and future improvements\
\
Use the official challenge templates for the AI log and\
decision log. Only record events, decisions, errors, and\
verification that actually occurred.\
\
EXECUTION REQUIREMENTS\
\
Do not merely generate a code sample or mockup. Create the\
working application in the repository.\
\
Run the application and automated tests. Report actual\
test outcomes, unresolved issues, and any deviations from\
the approved design.\
\
Keep implementation changes organized and make logical\
Git commits where possible. Do not expose secrets or\
credentials.\
\
If a required deployment credential or external account\
is unavailable, stop at that specific blocker and explain\
what I need to provide. Do not claim that deployment\
succeeded without verifying the live application.

---

## Codex progress update · 2026-12-28 02:52:19 UTC

I’ll start by checking the local Python, PostgreSQL, Git, and deployment tools. I’ll verify each phase against a real database and keep the deployment status separate from local results.

---

## Codex progress update · 2026-12-28 02:54:40 UTC

All four seed files match the official Git hashes. PostgreSQL is running in an isolated local cluster, with separate application and test databases. I’ll verify initialization and the health endpoint next.

---

## Codex progress update · 2026-12-28 02:55:57 UTC

Phase 1 passed. I initialized the schema twice and verified that `/health` could query PostgreSQL. The local sandbox blocks database sockets, so database-backed checks need elevated execution. I’ll now test uploads, malformed input, and batch isolation.

---

## Codex progress update · 2026-12-28 02:58:10 UTC

Phase 2 passed its first PostgreSQL integration test. The upload preserved all 187 rows, including original whitespace. A malformed follow-up upload created a failed batch with no raw rows and left the earlier import intact. I’ll build the validation and matching rules next.

---

## Codex progress update · 2026-12-28 02:59:00 UTC

The 11 rules tests passed. The engine reproduced 30 candidate groups involving 97 rows, and all 30 groups had conflicting listing dates. I’ll leave those dates unresolved for reviewers and test automatic consolidation separately with synthetic records that agree.

---

## Codex progress update · 2026-12-28 02:59:53 UTC

The reconciliation logic now keeps competing values linked to their original rows. I’m testing that reviewers can resolve or separate a group, that blocked records stay out of CSV exports, and that the decision and its audit entry persist together.

---

## Codex progress update · 2026-12-28 03:00:19 UTC

Phase 4 passed all 15 tests so far, including automatic consolidation, conflict resolution, rejection, export exclusion, and audit persistence. I’ll connect those workflows to the responsive interface and check the application in a browser.

---

## Codex progress update · 2026-12-28 03:04:48 UTC

The browser showed 32 exportable properties and 88 review items with date conventions unconfirmed. I also found a reporting problem. Adding `.00` to valid prices and uppercasing addresses counted as defects, which drove the initial score to zero. I’ll keep those changes in the audit trail and exclude routine display conversions from quality findings.

---

## Codex progress update · 2026-12-28 03:06:11 UTC

The expanded PostgreSQL suite passed 24 tests. After correcting the reporting rule, the sample produced 400 initial findings across 182 rows and 212 findings across 155 rows after automation. I’ll check a few remaining edge cases, including reopening decisions and preserving audit history when a group is split.

---

## Codex progress update · 2026-12-28 03:07:57 UTC

All 28 tests passed, including the new rollback, warning approval, and ZIP recovery checks. I restarted the local server and will verify that the earlier import is still accessible and that a fresh report uses the corrected metrics.

---

## Codex progress update · 2026-12-28 03:08:26 UTC

The original report survived restart, and the second import displayed the corrected score and source breakdown. I’ll finish the documentation and submission logs. Public deployment is blocked because there’s no authenticated Railway CLI, deployment token, or linked Git remote in this workspace.

---

## Codex response · 2026-12-28 03:11:25 UTC

# PropTrust — Implementation complete locally

PropTrust is implemented in your repository and running against PostgreSQL.

**[Open PropTrust locally](http://127.0.0.1:8031/)**

The application is functional. Public deployment remains blocked by unavailable hosting credentials.

## 1. Implementation status

| Phase | Status |
|---|---|
| Foundation and database | ✅ Complete |
| CSV ingestion | ✅ Complete |
| Data quality engine | ✅ Complete |
| Reconciliation and auditability | ✅ Complete |
| Responsive user interface | ✅ Complete |
| Automated testing | ✅ 28 tests passed |
| Documentation | ✅ Complete |
| Public deployment | ⏳ Blocked |

## 2. Actual processing results

I imported the official `messy-properties.csv` through the application with ambiguous date conventions unconfirmed.

| Metric | Actual result |
|---|---:|
| Imported source records | 187 |
| Canonical property candidates | 120 |
| Detected duplicate groups | 30 |
| Ready for export | 32 |
| Requiring human review | 88 |
| Rejected | 0 |
| Initial findings | 400 |
| Findings after automation | 212 |
| Automatically resolved findings | 188 |
| Automatic resolution rate | 47% |
| Initial input quality | 2.7% |
| Post-automation input quality | 17.1% |

All metrics are calculated from persisted processing results.

The conservative review count is intentional. All 30 suspected duplicate groups contain conflicting listing dates, and 39 source records contain ambiguous dates under the unconfirmed parsing policy.

## 3. Testing and verification

The final automated test execution produced:

```text
28 passed, 1 warning in 1.00s
```

Tests covered normalization, validation, duplicate detection, manual corrections, approval, rejection, export exclusion, immutability, transaction rollback and persistence.

I also verified:

- Sample dataset import through the browser.
- Review queue and duplicate comparison.
- Clean-record browsing.
- Responsive layouts at 390px width.
- Import persistence after restarting the application.
- Original dataset hashes against the official repository.
- Dependency consistency.

The remaining warning concerns Starlette's deprecated HTTPX test-client integration. It did not cause test failures.

## 4. Engineering correction made during implementation

The first version incorrectly counted routine decimal formatting and address capitalization as quality defects. That produced 1,353 findings and an initial quality score of zero.

I corrected the measurement policy, retained those transformations in the audit history, and added a regression test.

The corrected report is available in **Import #2** in the browser workspace. Import #1 retains its original historical measurements.

## 5. Repository deliverables

- [README.md](<./README.md>)
- [AI_LOG.md](<./AI_LOG.md>)
- [DECISION_LOG.md](<./DECISION_LOG.md>)
- [Application source](<./app>)
- [Automated tests](<./tests>)
- [Original datasets](<./data>)
- [Dockerfile](<./Dockerfile>)

Four logical Git commits have been created. The working tree is clean.

## 6. Deviations and limitations

- Database initialization uses repeatable SQLAlchemy schema creation and PostgreSQL triggers. Alembic migrations were deferred.
- Canonical fields use JSONB with explicit Python validation and decimal conversion.
- Reviewers are identified through anonymous browser workspaces.
- Duplicate groups support complete consolidation or separation. Partial subgroup merging is deferred.
- The Dockerfile is prepared but has not been built or verified.
- Full AI conversation export and the narrated submission video remain outstanding.

## 7. Deployment blocker

The workspace currently has no configured Git remote, authenticated Railway CLI or Railway deployment token.

**To proceed with public deployment, I need an authenticated Railway account and a GitHub repository destination.** Please sign in through the respective services without sharing passwords or tokens in chat.

Once access is available, the remaining work is to publish the repository, provision persistent PostgreSQL, deploy the application, verify the public workflow and confirm persistence across a redeployment.

**Current verdict:** PropTrust is locally functional, tested and committed. It is not yet submission-ready because the mandatory public deployment remains outstanding.

---

## Candidate · 2026-12-28 03:12:58 UTC

```text
The initial implementation is complete. Now act as a
skeptical senior software engineer reviewing the product.

Assume that the implementation may be incorrect even if
the application runs and its existing tests pass.

Review the code for:

1. Incorrect or overly aggressive deduplication.
2. Loss of original data or source provenance.
3. Silent coercion of invalid values.
4. Approval of records that should remain invalid.
5. Incorrect dashboard counts or misleading quality metrics.
6. Data corruption across repeated imports.
7. Persistence failures after application restart.
8. Export of unresolved or rejected records.
9. Unhandled CSV parsing errors.
10. Inadequate test coverage.

Construct an independent adversarial dataset containing
edge cases that could expose weaknesses in the current
implementation.

Include multiple units at the same street address,
conflicting prices, missing fields, ambiguous dates,
invalid numeric values, and repeated imports.

For every test case, state the expected behavior before
executing the system.

Compare actual behavior with expected behavior and report
the discrepancies with file and function references.

Prioritize findings by severity. Fix confirmed defects,
add regression tests, and rerun the complete test suite.

Do not modify tests merely to make incorrect behavior pass.
Report any risks that remain unresolved.
```

---

## Codex progress update · 2026-12-28 03:13:01 UTC

I’ll inspect the current code, write down expected outcomes for an independent set of edge cases, then run them against the unchanged implementation. I’ll preserve the baseline results before fixing defects and rerunning the full suite.

---

## Codex progress update · 2026-12-28 03:13:11 UTC

I found three paths worth testing closely. A missing unit can link two known apartments, a rejected record can regain an address another property now uses, and Python’s strict CSV parser can accept quotes inside unquoted fields. I’ll test each path through approval and export where applicable.

---

## Codex progress update · 2026-12-28 03:15:29 UTC

The unchanged application failed 13 of 30 new checks. The most serious failures allowed distinct apartments to be approved together, exported an address with no street, and let an old approval cover a new warning. The restart check passed. I’ll fix the approval and export paths first, then address parsing, repeat uploads, and reporting.

---

## Codex progress update · 2026-12-28 03:16:21 UTC

The first fixes now reject mixed-unit consolidation, guard repeat imports during processing, and validate CSV quoting. I also found a reporting gap. When a policy change blocks a previously approved property, it can disappear from both the clean list and the review queue. I’ll add a test for that case and verify it against the original commit.

---

## Codex progress update · 2026-12-28 03:17:33 UTC

The full suite passed 63 tests. I also reran all 35 adversarial checks against a temporary copy of the original commit. Sixteen failed there, including the dashboard and combined-approval controls. I’ll review the final diff and document each case alongside its expected and observed behavior.

---

## Codex progress update · 2026-12-28 03:18:20 UTC

The review report now maps each failure to the responsible functions and regression tests. I’ll restart the local PropTrust server with the fixes, verify its health endpoint, and save the changes in Git. The original test files and official datasets are unchanged.

---

## Codex response · 2026-12-28 03:20:18 UTC

# PropTrust — Adversarial engineering review

**Review complete. Confirmed defects fixed and regression-tested.**

The original implementation passed its existing 28 tests but contained significant correctness weaknesses that the original suite did not detect.

## 1. Test results

I constructed an independent 19-record adversarial CSV and defined expected behavior before executing the tests.

| Test suite | Before fixes | After fixes |
|---|---:|---:|
| Existing tests | 28 passed | 28 passed |
| New adversarial tests | 19 passed, 16 failed | 35 passed |
| **Combined** | **47 passed, 16 failed** | **63 passed, 0 failed** |

The original tests remain unchanged. No acceptance criteria were weakened to obtain passing results.

## 2. Confirmed defects

### High severity

| Finding | Original behavior | Correction |
|---|---|---|
| Incorrect apartment consolidation | A missing unit could connect two distinct apartments into one approved property. | Require separation when known units disagree. |
| Invalid property identity | `80 Unit 4` could qualify without a street name. | Validate street information independently of unit information. |
| Invalid city acceptance | A numeric-only city could reach export. | Require alphabetic city information. |
| Fabricated source attribution | One correction could assign the same source to multiple unattributed records. | Require independent source attribution. |
| Duplicate approval after reopening | A rejected property could be reopened and approved despite a newly conflicting identity. | Recheck active property identities during approval. |
| Unseen warning approval | An edit could introduce and immediately acknowledge a suspicious price. | Require renewed review of newly introduced warnings. |
| Stale approval eligibility | Previously approved records could remain exportable after validation thresholds changed. | Verify warning acknowledgments against current values and approval history. |

Primary corrections are in [rules.py](<./app/rules.py>) and [workflow.py](<./app/workflow.py>).

### Medium severity

| Finding | Correction |
|---|---|
| Simultaneous identical uploads both succeeded | Added PostgreSQL transaction locking around import reservation. |
| Malformed CSV containing bare quotation marks was accepted | Added explicit CSV quotation validation. |
| Oversized headers bypassed field limits | Enforced header length limits. |
| `St#8` and `St Apt 8` produced separate candidates | Added compact unit normalization. |
| Unknown city casing created false conflicts | Unified identity and field comparison semantics. |
| Newly invalidated records disappeared from review counts | Included current validation failures in dashboard metrics and review results. |
| Unsafe consolidated approval controls remained available | Updated the interface and enforced restrictions server-side. |

Corrections are in [ingest.py](<./app/ingest.py>), [main.py](<./app/main.py>) and the review template.

## 3. Adversarial dataset

[Download adversarial.csv](<./tests/fixtures/adversarial.csv>)

The dataset includes:

- Different apartments and unspecified units at the same address.
- Equivalent compact and expanded unit identifiers.
- Repeated external property IDs.
- Conflicting listing prices.
- Ambiguous and impossible dates.
- Malformed currency and numeric representations.
- Missing fields and unknown sources.
- Leading-zero ZIP codes.
- Compatible duplicate records.
- Suspicious but potentially legitimate prices.
- Original whitespace and additional source columns.

### Actual export comparison

| Scenario | Before | After |
|---|---|---|
| Equivalent compact-unit records | One record exported independently | Correctly consolidated |
| Property without a street name | Incorrectly exported | Blocked |
| Compatible conventional duplicates | Correctly consolidated | Correctly consolidated |
| Conflicting prices | Blocked | Blocked |
| Ambiguous dates | Blocked | Blocked |

The corrected application preserves all 19 original records and exports exactly two eligible consolidated properties from this dataset.

## 4. Behaviors verified as correct

Several suspected weaknesses were investigated without finding a failure.

- Original CSV bytes and raw field values survived normalization.
- Leading-zero ZIP codes were preserved.
- Explicitly different apartment numbers remained distinct.
- Invalid numeric values could not be approved unchanged.
- Rejected records remained excluded from exports.
- Sequential repeated imports preserved independent decisions.
- Malformed imports did not overwrite completed imports.
- Review decisions and audit history survived a fresh application process.
- Failed audit persistence rolled back the associated business modification.

## 5. Remaining risks

| Risk | Severity | Recommendation |
|---|---|---|
| Anonymous reviewer identity | Medium | Add authenticated reviewer accounts before production use. |
| Incomplete address verification | Medium | Introduce authoritative address verification if production accuracy requires it. |
| Whole-group separation only | Medium | Support selective consolidation of individual group members. |
| Interrupted imports can remain in processing status | Medium | Add stale-import recovery. |
| Historical batches retain previous grouping decisions | Medium | Introduce explicit, versioned reprocessing. |
| Synchronous processing at larger volumes | Medium | Load-test and optimize before increasing limits. |
| Starlette HTTPX deprecation warning | Low | Address during dependency maintenance. |

The restart verification covered a fresh application process using PostgreSQL. Hosting redeployment, database failover and infrastructure recovery remain unverified.

## 6. Review deliverables

- [Complete engineering review and acceptance matrix](<./REVIEW.md>)
- [Independent adversarial dataset](<./tests/fixtures/adversarial.csv>)
- [35 new regression tests](<./tests/test_adversarial.py>)
- [Updated README](<./README.md>)
- [Updated AI log](<./AI_LOG.md>)

The review document contains the individual expected outcomes, original observations, severity classifications, responsible functions and corrections.

## 7. Final verification

| Check | Result |
|---|---|
| Complete pytest suite | **63 passed** |
| Failed tests | **0** |
| Warnings | 1 dependency deprecation |
| PostgreSQL persistence | Verified |
| Application restart | Verified |
| Health endpoint | HTTP 200 |
| Original tests modified | No |
| Official seed datasets modified | No |
| Git working tree | Clean |

**Git commit:** `dbf05a6`

**[Open the corrected PropTrust application](http://127.0.0.1:8031/)**

### Senior engineering verdict

PropTrust is substantially more reliable following this review. The most valuable assessment evidence is that independent adversarial testing exposed 16 failing checks despite the original green test suite.

I recommend proceeding to deployment verification after hosting access is available, while retaining the documented limitations in the submission.

---

## Candidate · 2026-12-28 03:20:41 UTC

```text
Review PropTrust from the perspective of a property company
manager who is unfamiliar with the implementation and
has only a few minutes to understand an import.

Evaluate whether the user can immediately answer:

- How many records arrived?
- How many contained problems?
- What was corrected automatically?
- Which records still require a decision?
- Why was a particular record flagged?
- What happened to the original source data?
- How can trusted data be exported?

Inspect all major screens at desktop and mobile widths.

Improve information hierarchy, loading states, empty states,
error feedback, table responsiveness, form accessibility,
and review decision clarity.

Remove distracting UI elements and unnecessary explanatory
content. Prioritize actionable information.

Verify that every visible button performs a real operation
and that every dashboard metric is derived from persisted
application data.

Do not introduce unrelated features or redesign the
architecture. Focus on polishing the existing core flow.
```

---

## Codex progress update · 2026-12-28 03:20:44 UTC

I’ll walk through the existing screens at desktop and phone widths, then tighten the import summary and review flow around the seven questions a manager needs answered. I’ll check the controls and reported counts against PostgreSQL as I go.

---

## Codex progress update · 2026-12-28 03:21:18 UTC

On the original phone layout, the review queue ran over 22,000 pixels and the four-source detail page over 6,700. The overview also hid export while reviews were pending. I’ll bring affected rows, automatic fixes, and both next actions to the top, then put disputed fields ahead of the full source comparison.

---

## Codex progress update · 2026-12-28 03:22:59 UTC

The overview now shows rows received, rows with problems, pending properties, and exportable properties together. Open issue counts lead to filtered review lists. I’ll simplify the decision page next so reviewers can see which source supplied each option and keep their edits if validation fails.

---

## Codex progress update · 2026-12-28 03:25:11 UTC

All 63 existing tests still pass. I’ll now check the rendered screens at both widths and use a separate synthetic batch to exercise the decision buttons without changing your previous reports.

---

## Codex progress update · 2026-12-28 03:27:28 UTC

I verified a real CSV download and exercised source selection, saving, approval, separation, rejection, reopening, and search in the browser. I noticed two remaining issues. A missing group price could be labeled “Disputed,” and single-result counts used plural wording. I’ll fix those and add checks that reconcile the dashboard with stored rows, findings, and export eligibility.

---

## Codex progress update · 2026-12-28 03:28:36 UTC

All 66 tests pass. The new checks compare the report with PostgreSQL records, issue counts, source totals, and exported property IDs. I’ll do a final browser pass on validation feedback, pagination, and the sample import button.

---

## Codex progress update · 2026-12-28 03:29:11 UTC

The browser showed eight properties under the conflicting-price filter and kept the filter when I returned from a record. An invalid approval was blocked, focus moved to the error, and the draft reason stayed intact. I’ll make the remaining generic format errors more specific before the final test run.

---

## Codex response · 2026-12-28 03:30:04 UTC

# PropTrust — Product usability review complete

**[Open the updated application](http://127.0.0.1:8031/)**

I reviewed and polished the existing workflow from a property manager’s perspective, without changing the architecture or data quality rules.

## 1. Manager usability assessment

The updated import overview immediately answers the seven business questions using actual persisted data from the supplied dataset.

| Manager's question | Updated application |
|---|---|
| How many records arrived? | **187** rows received |
| How many contained problems? | **182** affected rows |
| What was corrected automatically? | **188** findings resolved, broken down by type |
| Which properties require decisions? | **88** properties with direct review links |
| Why was a record flagged? | Field-specific explanations and source comparisons |
| What happened to original data? | Preserved original rows with accessible audit history |
| How can trusted data be exported? | Prominent **Export all 32 · CSV** action |

## 2. Improvements implemented

### Import overview
- Prioritized actionable metrics.
- Added automatic correction breakdowns.
- Linked outstanding issue categories directly to filtered review queues.
- Made export available while other properties await review.
- Clarified the distinction between source rows and consolidated properties.

### Review queue and decisions
- Added pagination with 15 properties per page.
- Replaced technical issue codes with readable descriptions.
- Moved disputed fields ahead of the complete source comparison.
- Added source-labeled value selection buttons.
- Preserved entered values and decision reasons after validation failures.
- Improved approval, rejection and separation explanations.

### Mobile and accessibility
- Converted wide listing tables into responsive cards.
- Added visible keyboard focus indicators.
- Improved form labels and field-specific guidance.
- Added loading feedback and duplicate-submission prevention.
- Improved empty states, error messages and touch targets.

## 3. Verification

I inspected all major screens at **1280px desktop and 375px mobile widths**.

| Screen | Desktop | Mobile |
|---|---|---|
| Import and history | ✅ | ✅ |
| Import overview | ✅ | ✅ |
| Review queue | ✅ | ✅ |
| Duplicate comparison | ✅ | ✅ |
| Property decisions | ✅ | ✅ |
| Clean records | ✅ | ✅ |
| Rejected records | ✅ | ✅ |

I also exercised actual CSV upload and download, source selection, saving, approval, separation, rejection, reopening, search, filtering, pagination and validation feedback.

The interactive checks used a separate synthetic import, preserving your earlier reports.

## 4. Automated test results

```text
66 passed, 1 warning in 2.61s
```

Three additional tests verify dashboard metrics against PostgreSQL, review interactions, export eligibility and pagination.

The existing Starlette test-client deprecation warning remains.

## 5. Repository status

- **Git commit:** `bed5ef9`
- **Working tree:** Clean
- **Application health:** HTTP 200
- **Architecture:** Unchanged
- **Existing tests:** Unmodified

The application is ready for your visual review. Public deployment remains outstanding, and responsive testing used browser viewport emulation rather than physical mobile devices.

---

## Candidate · 2026-12-28 03:30:09 UTC

```text
Prepare PropTrust for deployment using a Python-compatible
web hosting service and a managed PostgreSQL database.

Requirements:

- Provide a reproducible production build and start command.
- Configure DATABASE_URL and other necessary environment
  variables securely.
- Ensure the production application does not depend on
  temporary local files or a local-only database.
- Ensure database initialization and migrations are safe
  to execute on deployment.
- Exclude secrets and credentials from source control.
- Provide a public demo using synthetic data only.
- Document any security or authentication limitations
  of the demo environment.

Deploy the application if the required accounts and access
are available. Otherwise, provide the exact remaining steps
and identify the specific blocker.

After deployment, perform a live end-to-end smoke test:

1. Open the public URL.
2. Import the supplied dataset.
3. Verify calculated data quality results.
4. Open a flagged record.
5. Edit or resolve the record.
6. Refresh the page and verify persistence.
7. Export the clean dataset.
8. Redeploy or restart the application and confirm that
   stored records and review decisions remain available.

Report actual results and supporting evidence. Do not claim
success for deployment or testing that has not been
performed.
```

---

## Codex progress update · 2026-12-28 03:30:12 UTC

I’ll check for authenticated hosting access, review the production build and database startup, and verify what I can locally. I’ll keep public deployment and live smoke-test results separate from local checks.

---

## Codex progress update · 2026-12-28 03:32:03 UTC

Render opened to its sign-in page, and I found no authenticated hosting CLI or Git remote. I’ll prepare a Render Blueprint that wires the web service to managed PostgreSQL, then verify the Linux dependencies, database initialization, and restart behavior locally.

---

## Codex progress update · 2026-12-28 03:33:42 UTC

The Render Blueprint passed Render’s published schema check. I also verified the 22 pinned Linux wheel hashes with an offline pip dry run. Docker isn’t installed here, so I can’t claim the image itself builds. I’ll now add production configuration checks and restrict public imports to the supplied synthetic CSV.

---

## Codex progress update · 2026-12-28 03:35:35 UTC

The local smoke test passed across two Uvicorn processes. I imported 187 rows, corrected synthetic record R0047, and verified that the audit entry and all 33 exported rows survived the restart. All 75 tests passed. These are local results only. I’ll document the hosting steps and the remaining live checks.

---

## Codex progress update · 2026-12-28 03:36:33 UTC

The GitHub CLI check succeeded outside the network sandbox. Render still requires sign-in. I’ll prepare a private GitHub repository for the Blueprint so the source stays private while the eventual demo can be public. I found no credential matches in the Git history checks.

---

## Codex progress update · 2026-12-28 03:38:15 UTC

I verified that private GitHub `main` matches local commit `b471733`. Render authentication is the remaining blocker. Connecting the Render app would let me provision the Blueprint and run the public smoke test without asking you to paste credentials into chat.

---

## Codex response · 2026-12-28 03:38:47 UTC

# PropTrust — Deployment readiness report

**Deployment preparation is complete. Public deployment is blocked by Render authentication.**

The application has been pushed to your private GitHub repository.

**[Open PropTrust on GitHub](https://github.com/mrudulajethe/proptrust-intern-build)**

Verified commit: `b471733`

## 1. Deployment configuration

I selected Render because its Blueprint configuration supports provisioning the application and managed PostgreSQL together.

| Requirement | Status |
|---|---|
| Python-compatible hosting configuration | ✅ Prepared |
| Managed PostgreSQL configuration | ✅ Prepared |
| Reproducible production dependencies | ✅ 22 pinned Linux packages |
| Docker base image | ✅ Pinned by digest |
| Secure environment variable references | ✅ Configured |
| Safe database initialization | ✅ Tested locally |
| Secrets excluded from Git | ✅ Verified |
| Synthetic-only demo configuration | ✅ Implemented |
| Private GitHub repository | ✅ Published |
| Docker image build | ⏳ Docker unavailable locally |
| Public deployment | ⏳ Authentication required |
| Public smoke test | ⏳ Pending deployment |

### Production build command

```bash
docker build --platform linux/amd64 -t proptrust-demo .
```

### Production start command

```bash
python -m uvicorn app.main:app \
  --host 0.0.0.0 \
  --port "${PORT:-8000}" \
  --no-access-log
```

Render will receive its database connection through a managed environment variable reference. No database password needs to be committed.

## 2. Actual verification results

### Automated tests

```text
75 passed, 1 warning in 3.14s
```

The additional deployment tests cover production database configuration, synthetic-only uploads, secure cookies and repeated database initialization.

### Local end-to-end deployment rehearsal

I executed a separate smoke test against PostgreSQL using two independent Uvicorn processes.

| Test | Actual result |
|---|---|
| Open application and health endpoint | ✅ Passed |
| Import supplied CSV | ✅ 187 rows |
| Verify affected records | ✅ 182 |
| Verify duplicate groups | ✅ 30 |
| Verify automatic corrections | ✅ 188 findings |
| Verify initial export eligibility | ✅ 32 properties |
| Open flagged record | ✅ R0047 |
| Correct missing bedrooms and approve | ✅ Passed |
| Refresh and verify decision | ✅ Passed |
| Export corrected dataset | ✅ 33 properties |
| Stop and restart application | ✅ Passed |
| Verify audit history after restart | ✅ Passed |
| Compare exported datasets after restart | ✅ Identical |

The first server process was `13115`. The replacement process was `13119`.

**These are local PostgreSQL-backed results. No public deployment or live hosting test has occurred.**

## 3. Remaining deployment steps

The GitHub repository is ready. Render currently presents a sign-in page.

### Recommended next step

**Connect your Render account using the available Render integration.**

Alternatively, deploy through the [Render Dashboard]([account dashboard URL redacted]) using these steps:

1. Sign in using GitHub.
2. Select **New → Blueprint**.
3. Authorize access to `mrudulajethe/proptrust-intern-build`.
4. Select the `main` branch.
5. Use the existing `render.yaml`.
6. Review the proposed web service and PostgreSQL database.
7. Click **Deploy Blueprint**.

These steps follow Render's [official Blueprint deployment instructions](https://render.com/docs/infrastructure-as-code).

The configuration provisions:

| Resource | Configuration |
|---|---|
| Web service | `proptrust-demo` |
| Database | `proptrust-demo-db` |
| PostgreSQL version | 18 |
| Region | Oregon |
| Health endpoint | `/health` |
| HTTPS cookies | Enabled |
| External database IP access | Disabled |
| Automatic code deployment | Disabled |

The Blueprint passed validation against Render's published configuration schema.

**Cost consideration:** The configuration requests free-tier resources. Render's free PostgreSQL databases expire after 30 days, and idle web services can spin down. Confirm that the assessment review period fits within those limitations. [Render free-tier documentation](https://render.com/docs/free)

## 4. Security and demo limitations

The public configuration includes:

- Secure, HTTP-only session cookies.
- Isolated browser workspaces.
- PostgreSQL evidence protection.
- Synthetic dataset enforcement.
- Non-root container execution.
- Runtime database credentials.
- Disabled application access logging.

The public demo permits the supplied synthetic CSV or the identical sample dataset. General compatible CSV ingestion remains available in development.

Remaining limitations include anonymous reviewer identities, no built-in rate limiting, and no automated data-retention cleanup. Free-text reviewer corrections must contain fictional information only.

## 5. Deployment deliverables

| File | Purpose |
|---|---|
| [DEPLOYMENT.md](https://github.com/mrudulajethe/proptrust-intern-build/blob/main/DEPLOYMENT.md) | Complete deployment and verification runbook |
| [render.yaml](https://github.com/mrudulajethe/proptrust-intern-build/blob/main/render.yaml) | Hosting and database configuration |
| [Dockerfile](https://github.com/mrudulajethe/proptrust-intern-build/blob/main/Dockerfile) | Production container |
| [requirements-linux.lock](https://github.com/mrudulajethe/proptrust-intern-build/blob/main/requirements-linux.lock) | Pinned, hash-verified dependencies |
| [scripts/smoke.py](https://github.com/mrudulajethe/proptrust-intern-build/blob/main/scripts/smoke.py) | Repeatable end-to-end smoke test |
| [Deployment tests](https://github.com/mrudulajethe/proptrust-intern-build/blob/main/tests/test_deployment.py) | Deployment regression coverage |

Once a public URL exists, the smoke test can be executed against it, including a pause for an actual hosting restart.

---

**Current verdict:** PropTrust is prepared for deployment and its source is safely published to GitHub. Render account access is the remaining blocker. No credentials need to be shared in chat.

---

## Codex progress update · 2026-12-28 03:40:17 UTC

Render is connected. I’ll check the selected workspace, available database capacity, and access to the private repository before applying the Blueprint.

---

## Candidate · 2026-12-28 03:40:49 UTC

**Question shown in chat**

Render requires you to confirm a workspace before I can access its resources. Should I use “My Workspace” (the only one listed) for the free PropTrust web service and PostgreSQL demo?

**My reply**

Yes, use My Workspace

---

## Codex progress update · 2026-12-28 03:42:09 UTC

GitHub confirmed that `main/render.yaml` matches the local file exactly. Render returned HTTP 400 before creating a deployment plan. The workspace is empty, and no web service or database has been provisioned. The remaining access step is to grant Render permission to read the private repository.

---

## Candidate · 2026-12-28 03:42:46 UTC

**Question shown in chat**

Render cannot read the private repository. In [account dashboard URL redacted] under Git Deployment Credentials, connect GitHub and grant Render access to mrudulajethe/proptrust-intern-build. Has that connection been authorized?

**My reply**

Yes, access is granted. Retry the Blueprint.

---

## Candidate · 2026-12-28 03:43:53 UTC

**Question shown in chat**

Render still returned HTTP 400 for both GitHub URL forms. The private branch and Blueprint are verified, but GitHub won’t let the CLI inspect Render’s installation. Which route should I use?

**My reply**

Keep everything private. I’ll check Render → Configure at [GitHub account settings URL redacted] and confirm access to proptrust-intern-build.

---

## Codex progress update · 2026-12-28 03:43:57 UTC

I’ll keep the repository private. Render needs both the [Git deployment credential]([account dashboard URL redacted]) and [GitHub App repository access](https://github.com/apps/render/installations/new). I’ll retry once the installation check is complete.

---

## Candidate · 2026-12-28 03:45:50 UTC

**Question shown in chat**

Once you’ve checked both settings, is the Render GitHub App installed for mrudulajethe with proptrust-intern-build included, and is that GitHub account linked under Render’s Git Deployment Credentials?

**My reply**

Yes, both are confirmed. Retry now.

---

## Codex progress update · 2026-12-28 03:46:44 UTC

Render’s Blueprint API still returned HTTP 400 after both settings were confirmed. I’ll check whether the dashboard can open the private repository directly. I won’t change its visibility.

---

## Codex response · 2026-12-28 03:46:55 UTC

Render still returns HTTP 400 when accessing the private repository, despite both permissions being confirmed.

I verified that the GitHub repository, `main` branch and `render.yaml` exist and match the local commit.

**Please sign in to Render in the browser tab I opened.** This will let me check the deployment directly through the dashboard.

The repository remains private. No infrastructure has been provisioned, and no public deployment or live smoke test has occurred yet.

---

## Candidate · 2026-12-28 03:47:57 UTC

Did not open any tab. Please open again.

---

## Codex progress update · 2026-12-28 03:48:01 UTC

I’ll reopen the Render sign-in page in a visible browser tab and hand it over to you.

---

## Codex response · 2026-12-28 03:48:20 UTC

I reopened Render in a visible browser tab and handed control to you.

Please sign in using GitHub and let me know once you're signed in.

[Open Render directly]([account dashboard URL redacted]) if the tab still doesn't appear.

---

## Candidate · 2026-12-28 03:50:19 UTC

I have signed in and granted the permissions. Check again.

---

## Codex progress update · 2026-12-28 03:50:23 UTC

I’ll check the signed-in dashboard and verify whether Render can now read the private Blueprint.

---

## Codex progress update · 2026-12-28 03:50:46 UTC

Render can now read the private repository. It accepted commit `b471733` and started provisioning PostgreSQL. I’ll monitor the web build and verify the public URL before testing the review workflow.

---

## Codex progress update · 2026-12-28 03:52:29 UTC

The public site is live at [proptrust-demo.onrender.com](https://proptrust-demo.onrender.com). The live import matched all expected counts. After I corrected R0047, the export increased from 32 to 33 properties. I’ll redeploy the same commit and compare the saved audit entry and CSV in the same session.

---

## Codex progress update · 2026-12-28 03:54:34 UTC

Render marked the second deployment live. The same workspace retained R0047’s reason and corrected value, and every parsed CSV row matched the pre-redeploy export. A separate browser workspace also loaded the sample successfully. I’ll update the private repository with the public URL, deployment evidence, and database expiry date.

---

## Codex response · 2026-12-28 03:55:52 UTC

# PropTrust is live! ✅

**[Open PropTrust — Public Demo](https://proptrust-demo.onrender.com/)**

The application has been successfully deployed to Render with managed PostgreSQL. Your GitHub repository remains private.

## Deployment status

| Component | Status |
|---|---|
| Public HTTPS application | ✅ Live |
| Docker production build | ✅ Successful |
| Managed PostgreSQL 18 | ✅ Available |
| Database initialization | ✅ Successful |
| Health endpoint | ✅ Healthy |
| Synthetic-only demo | ✅ Verified |
| Redeployment persistence | ✅ Verified |

## Live end-to-end smoke test

All eight requested verification steps passed against the public application.

| Test | Actual result |
|---|---|
| Open public URL | ✅ Passed |
| Import supplied CSV | ✅ 187 records |
| Verify quality metrics | ✅ Matched expected results |
| Open flagged record | ✅ R0047 |
| Correct and approve record | ✅ Bedrooms updated to 3 |
| Refresh and verify persistence | ✅ Passed |
| Export trusted CSV | ✅ 33 properties |
| Redeploy and verify persistence | ✅ Identical exported records and retained audit history |

### Verified dashboard results

| Metric | Before review | After review |
|---|---:|---:|
| Imported rows | 187 | 187 |
| Ready properties | 32 | 33 |
| Pending review | 88 | 87 |
| Duplicate groups detected | 30 | 30 |

I also opened the deployed application in a separate browser workspace and successfully loaded the sample dataset.

## Important hosting information

Both services are running on Render's free plans.

**The PostgreSQL database expires on January 27, 2027, at 03:50 UTC**, unless upgraded. The free web service may also take longer to respond after inactivity.

## Submission links

- **Live application:** [proptrust-demo.onrender.com](https://proptrust-demo.onrender.com/)
- **GitHub repository:** [proptrust-intern-build](https://github.com/mrudulajethe/proptrust-intern-build)
- **Health endpoint:** [Check health](https://proptrust-demo.onrender.com/health)
- **Deployment evidence:** [DEPLOYMENT.md](https://github.com/mrudulajethe/proptrust-intern-build/blob/main/DEPLOYMENT.md)
- **Engineering review:** [REVIEW.md](https://github.com/mrudulajethe/proptrust-intern-build/blob/main/REVIEW.md)

The README, AI log, decision log and deployment documentation have been updated and pushed. The Git working tree is clean.

**Remaining submission tasks:** record the narrated walkthrough, attach your AI interaction history, and grant evaluators access to the private repository.

The deployment requirement is now complete.

---

## Candidate · 2026-12-28 03:56:44 UTC

```text
Conduct a final assessment readiness review against the
official Manpow Build Challenge README and Track 3
specification.

Create a traceability matrix with the following columns:

- Requirement
- Implementation location
- Verification method
- Actual result
- Remaining limitation

Verify every general challenge requirement and every
Track 3 mandatory requirement.

Review the repository as if you are an evaluator who
has never seen this project before.

Check that:
- The deployed application is accessible.
- The core workflow functions end to end.
- Data survives refresh and redeployment.
- The mobile interface is usable.
- The core business logic is tested.
- README instructions are reproducible.
- The official AI log and decision log are complete.
- No sensitive credentials are present.
- All claims are supported by actual evidence.

Generate an outline for a 3–5 minute demonstration video.

Do not invent performance improvements, test results,
deployment evidence, or AI interaction history. Identify
anything still needing manual verification before
submission.
```

---

## Codex progress update · 2026-12-28 03:56:47 UTC

I’ll recheck the official requirements, test the public demo and clean-clone setup, and compare the submission files with the official templates. I’ll mark anything that still needs your confirmation.

---

## Codex progress update · 2026-12-28 04:03:45 UTC

The public demo opened without a login, and I could reach R0047’s review controls at phone width. GitHub shows a private repository with no non-admin collaborators. My first clean-clone health check ran before the server responded, so I’ll retry with a readiness check and run the full suite from that clone.

---

## Codex progress update · 2026-12-28 04:05:07 UTC

The clean clone passed all 75 tests, with one deprecation warning. A fresh live import also passed. After I approved a synthetic correction, the export grew from 32 to 33 rows and stayed identical on recheck. I’ll distinguish that refresh check from the earlier verified Render redeployment in the matrix.

---

## Codex progress update · 2026-12-28 04:06:47 UTC

The matrix now covers all nine general requirements and six Track 3 minimums. The main evaluation risk is that the public demo accepts only the supplied CSV. I’ve documented how to test unseen synthetic files locally and separated the remaining submission tasks from the verified product behavior.

---

## Codex response · 2026-12-28 04:07:52 UTC

# PropTrust — Final assessment readiness review

**Verdict: The application meets all six mandatory Track 3 requirements within the tested scope. The submission package is still incomplete.**

I completed the assessment against the official [Manpow README](https://github.com/manpow/intern-build-challenge#the-floor), [Track 3 specification](https://github.com/manpow/intern-build-challenge/blob/main/tracks/03-messy-property-data.md) and [submission checklist](https://github.com/manpow/intern-build-challenge/blob/main/templates/SUBMISSION.md).

### Deliverables

- [Full traceability matrix and demonstration outline](https://github.com/mrudulajethe/proptrust-intern-build/blob/main/READINESS.md)
- [Updated README](https://github.com/mrudulajethe/proptrust-intern-build/blob/main/README.md)
- [AI log](https://github.com/mrudulajethe/proptrust-intern-build/blob/main/AI_LOG.md)
- [Decision log](https://github.com/mrudulajethe/proptrust-intern-build/blob/main/DECISION_LOG.md)
- [Deployment evidence](https://github.com/mrudulajethe/proptrust-intern-build/blob/main/DEPLOYMENT.md)

All documentation changes were committed and pushed to the private repository in commit `2feee68`.

## 1. General challenge requirements

| Requirement | Result | Evidence |
|---|---|---|
| Accessible deployed application | ✅ Pass | [Public demo](https://proptrust-demo.onrender.com/) opened without login |
| Complete core workflow | ✅ Pass | Live import, review, correction and export |
| Persistence across refresh and redeployment | ✅ Pass | Fresh HTTP verification and earlier verified Render redeployment |
| Usable mobile layout | ✅ Pass | Browser inspection at 375 × 812 |
| Core business logic tests | ✅ Pass | 75 automated tests passed |
| Shared repository and reproducible README | ⚠️ Partial | Clean clone successful, evaluator access outstanding |
| AI log and interaction history | ⚠️ Partial | Log exists, full history and personal reflection outstanding |
| Decision log | ✅ Content complete | All official template sections covered |
| 3–5 minute demonstration | ❌ Pending | Outline prepared, recording required |

## 2. Track 3 mandatory requirements

| Requirement | Result | Verification |
|---|---|---|
| Import messy CSV through the product | ✅ Pass | 187 records imported live |
| Before-and-after problem counts | ✅ Pass | Database reconciliation tests and live dashboard |
| Explainable duplicate handling | ✅ Pass | 30 groups detected and matching rules tested |
| Persistent approval, rejection and editing | ✅ Pass | Live correction and automated workflow tests |
| Clean-data export | ✅ Pass | Export contents parsed and verified |
| Validation or deduplication tests | ✅ Pass | PostgreSQL-backed suite and adversarial fixtures |

The [complete five-column traceability matrix](https://github.com/mrudulajethe/proptrust-intern-build/blob/main/READINESS.md) includes implementation locations, verification methods, actual results and remaining limitations for each requirement.

## 3. Actual verification results

### Fresh production smoke test

A new import was performed against the public deployment.

| Metric | Actual result |
|---|---:|
| Imported source records | 187 |
| Records containing problems | 182 |
| Initial validation findings | 400 |
| Automatically resolved findings | 188 |
| Remaining findings | 212 |
| Duplicate groups | 30 |
| Candidate properties | 120 |
| Initially requiring review | 88 |
| Initially exportable | 32 |

I corrected the missing bedroom count on `R0047` using an explicitly fictional value of three bedrooms and supplied an audit reason.

| After approval | Result |
|---|---:|
| Requiring review | 87 |
| Exportable properties | 33 |
| Corrected property included in export | ✅ |
| Audit reason retained | ✅ |
| CSV unchanged on subsequent verification | ✅ |

The earlier deployment test verified persistence across two actual Render deployments. This final review independently repeated the HTTP workflow without triggering another deployment.

### Clean-clone verification

I cloned the private repository into a fresh directory, installed dependencies in a new virtual environment, initialized an isolated PostgreSQL database and started the application.

```text
Health endpoint: HTTP 200
Dependency check: Passed
Automated tests: 75 passed
Warnings: 1
Test duration: 3.26 seconds
```

The warning concerns deprecated Starlette TestClient integration. No tests failed.

### Security and data integrity

- All four supplied dataset files matched the official repository hashes.
- No live credentials were identified in the Git history screening.
- Environment files and local PostgreSQL storage are excluded from source control.
- Production database credentials are supplied through Render.
- Mobile review controls and export navigation were reachable.

Credential screening cannot guarantee the absence of every possible secret. The eventual conversation export and video also require inspection.

## 4. Remaining risks

### High priority — submission blockers

| Outstanding item | Required action |
|---|---|
| Private repository access | Grant Manpow evaluators read access and verify they can open it. |
| AI interaction history | Export or share the complete interaction history for every AI tool used. |
| Personal AI reflection | Complete the independent contribution and AI trust sections in `AI_LOG.md` using your own experience. |
| Demonstration video | Record, upload and verify a 3–5 minute narrated walkthrough. |
| Assessment timing | Supply your actual start time, end time, timezone and approximate working hours. |
| Candidate information | Include your name, email and resume or LinkedIn profile. |

### Technical limitations to disclose

- **Unseen CSV files:** The public deployment deliberately accepts only the supplied synthetic dataset. Other compatible synthetic files can be tested locally. This presents an evaluation risk if Manpow attempts an unseen upload directly against the public URL.
- **Database expiration:** Render reports that the free PostgreSQL database expires on **January 27, 2027 at 03:50 UTC**, unless upgraded.
- **Authentication:** Browser workspaces provide isolation without verified reviewer identities.
- **Mobile testing:** Browser emulation passed. Physical-device testing remains unverified.
- **Originality and timing:** Git history alone cannot establish compliance with the challenge's seven-day start requirement and 24-hour build window.

## 5. Recommended demonstration video

**Target duration — four minutes**

| Time | Demonstration |
|---|---|
| 0:00–0:30 | Introduce the property analyst and the problem of conflicting feeds. |
| 0:30–1:05 | Import the supplied CSV and explain affected records, findings and automated corrections. |
| 1:05–1:45 | Search for 2765 Walnut. Show the conflicting $147,000 and $1,200 prices. Explain conservative duplicate matching and why fuzzy matching was excluded. |
| 1:45–2:45 | Open R0047, inspect the original data, enter a fictional correction, provide a reason and approve. Refresh and inspect the audit history. |
| 2:45–3:15 | Demonstrate the increase from 32 to 33 exportable records and download the CSV. |
| 3:15–3:45 | Explain the AI-generated scoring mistake that counted display formatting as defects, how it was discovered and the regression test added. |
| 3:45–4:00 | Explain the next priority of authenticated reviewer ownership. |

Use the deployed application, your own voice and a fresh browser workspace.

## 6. Final recommendation

**Freeze feature development and finish the submission materials.**

The application demonstrates the mandatory workflow, explainable business rules, persistent storage, auditability and independent regression testing.

The greatest remaining assessment risks are incomplete submission evidence and evaluator access. I would resolve those before spending additional time on application features.

**Live application:** [https://proptrust-demo.onrender.com](https://proptrust-demo.onrender.com/)

**Private repository:** [mrudulajethe/proptrust-intern-build](https://github.com/mrudulajethe/proptrust-intern-build)

---

## Candidate · 2026-12-28 04:12:20 UTC

Help me with these now -&#x20;



## Remaining risks

### High priority — submission blockers

| Outstanding item       | Required action                                                                                       |
| ---------------------- | ----------------------------------------------------------------------------------------------------- |
|                        |                                                                                                       |
| Personal AI reflection | Complete the independent contribution and AI trust sections in `AI_LOG.md` using your own experience. |
| Demonstration video    | Record, upload and verify a 3–5 minute narrated walkthrough.                                          |
|                        |                                                                                                       |



| Help me fill the AI_log and give me demonstration video script. |
| --------------------------------------------------------------- |

---

## Codex progress update · 2026-12-28 04:12:23 UTC

I’ll check the current AI log and the live workflow labels, then draft a first-person reflection and a timed script you can read while recording.

---

## Codex response · 2026-12-28 04:13:16 UTC

I've prepared both documents in your project.

- **[Updated AI_LOG.md](<./AI_LOG.md>)**
- **[Full demonstration video script](<./DEMO_SCRIPT.md>)**

## 1. Personal AI reflection

I've replaced the unfinished section in `AI_LOG.md` with the following.

### What I did without AI

> I chose Track 3, specified the stack and set the rules for what a reviewer could trust. I required the original rows to stay unchanged, apartment numbers to survive matching and unresolved records to stay out of the export. I also asked for expected outcomes before running adversarial tests so we could judge the implementation against those rules.
>
> I wouldn’t let AI decide which source wins a price dispute. Three feeds could repeat the same mistake. On a team, I’d ask AI to surface the disagreement and test the export rules. I’d leave the decision to a reviewer who can cite evidence and record a reason.

This reflects your actual directions throughout the project. Please confirm that the personal reflection represents your views before submitting it.

## 2. Demonstration video script

**Target duration — 4 minutes 15 seconds**

**Application — [Open PropTrust](https://proptrust-demo.onrender.com/)**

The complete word-for-word script is in `DEMO_SCRIPT.md`, including navigation instructions. Here's the recording sequence.

| Time | What to demonstrate |
|---|---|
| 0:00–0:30 | Introduce the business problem |
| 0:30–1:10 | Import the dataset and explain metrics |
| 1:10–1:55 | Investigate conflicting duplicate prices |
| 1:55–2:55 | Resolve a missing value and inspect audit history |
| 2:55–3:25 | Export trusted records |
| 3:25–4:05 | Explain the AI mistake and future improvements |

### Opening hook

> Imagine you’re reviewing a home listed at a hundred and forty-seven thousand dollars. Then another feed puts the very same address at twelve hundred dollars. Would you send either price to your team?
>
> That’s the problem I chose for Track 3. I’m going to show you how a property analyst can use PropTrust to investigate that disagreement and still get the rest of the file out the door.

### Important recording cheat sheet

Keep these values available while recording.

| Action | Value |
|---|---|
| Import | Load sample dataset |
| Date confirmation | Leave unchecked |
| Duplicate search | `2765 Walnut` |
| Conflicting prices | $147,000 and $1,200 |
| Record to correct | `R0047` |
| Bedrooms | `3` |
| Decision reason | `Synthetic demo only — fictional follow-up confirms 3 bedrooms.` |
| Initial ready count | 32 |
| Final ready count | 33 |
| Final pending count | 87 |

### Closing statement

> My next priority would be reviewer accounts. Today the demo remembers a browser workspace. Before a team relied on these approvals, I’d want them to know exactly who made each decision.

## 3. Recording instructions

Since you're using a Mac:

1. Open PropTrust in a fresh private browser window.
2. Wait for the application to finish loading.
3. Press **Command + Shift + 5**.
4. Select **Record Selected Portion**.
5. Under **Options**, select your microphone.
6. Record the walkthrough using your own voice.
7. Upload to YouTube as **Unlisted** or use Loom.
8. Verify the video link in a private browser window.

**My recommendation:** Rehearse once before recording. Speak naturally and focus on explaining your decisions. Manpow explicitly wants to understand your thinking and product judgment.

The two documents are saved locally for your review. I have not pushed the first-person reflection, recorded a video or uploaded anything externally. The complete AI interaction history also remains outstanding.

---

## Candidate · 2026-12-28 04:15:44 UTC

The AI reflection looks good. Commit and push the updated AI_LOG.md and DEMO_SCRIPT.md to my private GitHub repository.

---

## Codex progress update · 2026-12-28 04:15:46 UTC

I’ll check the two files and confirm the GitHub repository is private, then commit and push only those files.

---

## Codex response · 2026-12-28 04:16:29 UTC

Successfully committed and pushed both files to your **private GitHub repository**.

- [AI_LOG.md](https://github.com/mrudulajethe/proptrust-intern-build/blob/main/AI_LOG.md)
- [DEMO_SCRIPT.md](https://github.com/mrudulajethe/proptrust-intern-build/blob/main/DEMO_SCRIPT.md)

**Commit:** [`3a41de7`](https://github.com/mrudulajethe/proptrust-intern-build/commit/3a41de7b547df4979353cb7f10974101f239a550)

Verified that GitHub received the commit, the repository remains private, and the local working tree is clean.

---

## Candidate · 2026-12-28 04:23:15 UTC

Act as an autonomous video production agent, technical\
product demonstrator, voiceover artist, and video editor.\
\
Your objective is to independently create, narrate, record,\
edit, upload, and deliver a professional demonstration\
video for my Manpow Software Development Intern Build\
Challenge submission.\
\
Complete the entire workflow without requiring my\
participation, narration, editing, or manual recording.\
\
PROJECT DETAILS\
\
Product: PropTrust\
Challenge: Track 3 — Messy Property Data\
Application: https\://proptrust-demo.onrender.com/\
Narration and navigation script: DEMO_SCRIPT.md\
Target duration: 4 minutes and 15 seconds\
Acceptable duration: 3–5 minutes\
Final deliverables: MP4 video and accessible video URL\
\
PHASE 1 — PREPARATION\
\
\- Read DEMO_SCRIPT.md and relevant project documentation.\
\- Inspect the deployed application.\
\- Understand its functionality and the business problem.\
\- Open a fresh, isolated browser session.\
\- Wait for the application to finish loading.\
\- Rehearse the complete workflow before recording.\
\- Verify expected records, metrics, and review actions.\
\- Adapt the walkthrough to actual application behavior\
&#x20; if discrepancies are discovered.\
\
PHASE 2 — AUTOMATED SCREEN RECORDING\
\
Use browser automation and screen capture tools to record\
genuine interactions with the deployed application.\
\
If conventional screen recording is unavailable, capture\
the actual browser interaction programmatically and assemble\
the footage using available video production tools.\
\
Do not substitute fictional screens, generated mockups,\
or simulated application functionality.\
\
Follow this recording sequence:\
\
0:00–0:30 — BUSINESS PROBLEM\
\
Display PropTrust and narrate:\
\
"Imagine you're reviewing a home listed at a hundred and\
forty-seven thousand dollars. Then another feed puts the\
very same address at twelve hundred dollars. Would you\
send either price to your team?\
\
That's the problem I chose for Track 3. I'm going to show\
you how a property analyst can use PropTrust to investigate\
that disagreement and still get the rest of the file out\
the door."\
\
0:30–1:10 — DATA IMPORT AND QUALITY METRICS\
\
\- Select Load sample dataset.\
\- Leave the date confirmation checkbox unchecked.\
\- Execute the import.\
\- Explain the resulting data quality metrics.\
\- Highlight the initial ready count of 32, if verified.\
\- Explain automated corrections, validation findings,\
&#x20; duplicate detection, and pending reviews.\
\
1:10–1:55 — CONFLICTING DUPLICATE INVESTIGATION\
\
\- Navigate to the reconciliation or review screen.\
\- Search for "2765 Walnut".\
\- Open the corresponding duplicate group.\
\- Display the conflicting prices of $147,000 and $1,200.\
\- Explain the conflicting source values.\
\- Explain why automatically selecting either price would\
&#x20; be unreliable without supporting evidence.\
\- Demonstrate source provenance and human oversight.\
\
1:55–2:55 — HUMAN REVIEW AND AUDIT HISTORY\
\
\- Locate record R0047.\
\- Open its review interface.\
\- Identify the missing bedroom count.\
\- Enter 3 as the bedroom count.\
\- Enter the following decision reason:\
\
&#x20; Synthetic demo only — fictional follow-up confirms\
&#x20; 3 bedrooms.\
\
\- Complete the review and approval action.\
\- Inspect the audit history.\
\- Highlight the original value, corrected value, and reason.\
\- Refresh the application to demonstrate persistence.\
\- Show the updated ready count of 33 and pending count\
&#x20; of 87, if confirmed by the application.\
\
2:55–3:25 — TRUSTED DATA EXPORT\
\
\- Navigate to the trusted records interface.\
\- Inspect the validated dataset.\
\- Execute the CSV export.\
\- Briefly display the exported file.\
\- Explain how unresolved and rejected records are excluded\
&#x20; according to the application's actual export rules.\
\
3:25–4:05 — AI VERIFICATION AND ENGINEERING DECISIONS\
\
\- Use the documented AI mistake from DEMO_SCRIPT.md or\
&#x20; the project's AI log.\
\- Explain how the mistake was identified and corrected.\
\- Highlight technical decisions, verification, and product\
&#x20; judgment.\
\- Do not invent mistakes, corrections, or test results.\
\
4:05–4:15 — CLOSING\
\
Narrate:\
\
"My next priority would be reviewer accounts. Today the\
demo remembers a browser workspace. Before a team relied\
on these approvals, I'd want them to know exactly who\
made each decision."\
\
End with a clean view of the PropTrust dashboard.\
\
PHASE 3 — AUTONOMOUS AI VOICEOVER GENERATION\
\
Generate the complete narration independently using an\
available high-quality text-to-speech or AI voice\
generation tool.\
\
You are explicitly authorized to use AI-generated narration.\
Do not ask me to record, provide, or approve voiceover audio.\
\
Voice specifications:\
\
\- Professional narrator.\
\- Natural, conversational delivery.\
\- Clear English pronunciation.\
\- Confident and technically knowledgeable tone.\
\- Natural pauses and emphasis.\
\- Approximately 135–155 words per minute.\
\- Consistent voice characteristics throughout.\
\- No robotic delivery or exaggerated promotional tone.\
\
Use a neutral synthetic voice. Do not clone or impersonate\
my personal voice.\
\
Use DEMO_SCRIPT.md as the primary narration source.\
Make minor adjustments only when necessary for timing,\
clarity, or verified changes in application behavior.\
\
Generate narration in separate sections if necessary\
to achieve precise synchronization.\
\
Automatically adjust pauses and section timing to fit\
the target video duration without compromising clarity.\
\
PHASE 4 — AUTOMATED VIDEO EDITING\
\
Combine the screen recording and generated narration into\
a professional, submission-ready product demonstration.\
\
Video specifications:\
\
\- Resolution: 1920 × 1080, where supported.\
\- Aspect ratio: 16:9.\
\- Frame rate: 30 FPS.\
\- Video codec: H.264.\
\- Audio codec: AAC.\
\- Container: MP4.\
\
Editing requirements:\
\
\- Synchronize voiceover with on-screen actions.\
\- Remove unnecessary loading delays.\
\- Trim accidental navigation and idle periods.\
\- Use subtle zoom effects to highlight important data.\
\- Maintain readable text and interface elements.\
\- Add accurate, synchronized captions.\
\- Maintain consistent audio volume.\
\- Use clean, minimal transitions.\
\- Avoid unnecessary background music.\
\- Ensure the cursor movement is smooth and deliberate.\
\
Include a brief, professional opening title:\
\
PropTrust\
Property Data Quality & Reconciliation\
Manpow Build Challenge — Track 3\
\
Do not include unrelated tabs, notifications, credentials,\
personal information, or account details.\
\
Export the completed video as:\
\
PropTrust_Manpow_Build_Challenge_Demo.mp4\
\
PHASE 5 — QUALITY ASSURANCE\
\
Independently review the complete exported video.\
\
Verify:\
\
\- Duration is between 3 and 5 minutes.\
\- Narration is clear and synchronized.\
\- Captions are accurate.\
\- Application text is readable.\
\- Every required workflow is demonstrated.\
\- All application metrics and actions are factual.\
\- No sensitive information is exposed.\
\- The video plays correctly from beginning to end.\
\
If any issue is detected, automatically correct it,\
re-render the video, and repeat verification.\
\
PHASE 6 — AUTONOMOUS UPLOAD AND PUBLISHING\
\
Upload the verified video using an available, authorized\
video hosting account or supported publishing integration.\
\
Preferred platform: YouTube\
Preferred visibility: Unlisted\
\
Video title:\
\
PropTrust | Manpow Software Development Intern Build\
Challenge | Track 3\
\
Video description:\
\
PropTrust is a property data quality and reconciliation\
platform developed for the Manpow Software Development\
Intern Build Challenge, Track 3: Messy Property Data.\
\
This demonstration covers automated CSV ingestion,\
deterministic data validation, duplicate reconciliation,\
human-in-the-loop review, auditability, persistent\
storage, and trusted data export.\
\
Live application:\
https\://proptrust-demo.onrender.com/\
\
Narration generated using AI.\
\
If YouTube is unavailable, automatically evaluate other\
authorized hosting options, including Loom or another\
platform that supports shareable video links.\
\
Select a hosting option that:\
\
\- Permits the uploaded video to be viewed by evaluators.\
\- Does not require viewers to sign in.\
\- Does not require individual access requests.\
\- Provides a stable, shareable URL.\
\- Does not require an unauthorized purchase or account\
&#x20; creation.\
\
Wait until upload and video processing are complete.\
\
PHASE 7 — FINAL VERIFICATION AND DELIVERY\
\
Retrieve the final video URL.\
\
Open it in a fresh private browser session and verify:\
\
\- The video is accessible without authentication.\
\- Playback works.\
\- The uploaded video matches the exported video.\
\- The runtime is within the required duration.\
\
Return:\
\
1\. Final shareable video URL.\
2\. Downloadable MP4 file or its verified location.\
3\. Final video duration.\
4\. Hosting platform.\
5\. Video visibility status.\
6\. Confirmation of successful independent playback.\
7\. Any deviations from DEMO_SCRIPT.md.\
8\. AI tools used for narration, recording, editing, and\
&#x20;  publishing.\
\
Document the AI-generated narration and video production\
process for inclusion in the challenge's AI usage log.\
\
AUTONOMOUS EXECUTION POLICY\
\
Operate independently from preparation through final\
delivery.\
\
Do not ask me to:\
\- Record my voice.\
\- Navigate the application.\
\- Capture footage.\
\- Edit the video.\
\- Synchronize narration.\
\- Generate captions.\
\- Upload the video manually.\
\- Review intermediate deliverables.\
\- Approve routine production decisions.\
\
Make reasonable technical and creative decisions\
independently.\
\
If a tool fails, attempt a supported alternative.\
If a recording fails, repeat it.\
If narration synchronization fails, adjust and re-render.\
If video verification fails, correct the video.\
\
Do not stop after producing a plan, script, storyboard,\
or instructions. The objective is a completed, uploaded,\
verified, submission-ready video.\
\
If an unavoidable authentication, permission, or tool\
availability blocker prevents completion, exhaust all\
authorized alternatives first. Deliver the completed MP4\
and clearly identify the remaining blocker.\
\
Never fabricate video files, upload confirmations,\
application results, or shareable URLs.\
\
Begin execution immediately.

---

## Codex progress update · 2026-12-28 04:23:19 UTC

I’ll rehearse the workflow on the deployed app, then capture the verified steps and build the narrated MP4. I’ll also check what publishing access is available.

---

## Codex progress update · 2026-12-28 04:25:32 UTC

The live rehearsal confirmed the initial counts and Walnut Drive price conflict. Approval returns to the review queue, so I’ve adjusted the walkthrough to reopen the approved record from Clean records before refreshing it. The installed synthetic voice also produced usable audio.

---

## Codex progress update · 2026-12-28 04:26:54 UTC

YouTube Studio is available in the signed-in browser. The recording run reached the live CSV download and confirmed that R0047’s approval and audit reason survived a refresh. I’ll publish after checking the assembled video.

---

## Codex progress update · 2026-12-28 04:28:53 UTC

The MP4 is exactly 4:15 at 1080p and 30 FPS. It decoded from start to finish without errors, and I checked the captions and key frames. I’ve submitted the file to YouTube Studio and will verify the unlisted link after processing.

---

## Codex progress update · 2026-12-28 04:30:12 UTC

YouTube confirmed publication and finished video processing. The MP4 measures 4:15, and Studio displays 4:16. I’m checking playback in a fresh signed-out browser before handing over the link.

---

## Codex progress update · 2026-12-28 04:32:18 UTC

The unlisted link played in a signed-out browser, and the title card matched the local export. The local MP4 passed a full decode. I’m checking the hosted closing scene separately because the player stalled when I jumped ahead.

---

## Codex response · 2026-12-28 04:33:42 UTC

The 4:15 PropTrust walkthrough is published on YouTube as **Unlisted**. [Watch the submission video]([superseded draft video URL redacted])

[Download the MP4](<./demos/PropTrust_Manpow_Build_Challenge_Demo.mp4>) · 1920 × 1080 · 30 FPS · H.264/AAC · Captioned

I verified that the YouTube link played without signing in and that its opening and closing scenes matched the local export. The local MP4 decoded from start to finish without errors.

The video uses captures from the deployed app. It shows the Walnut Drive price dispute, the fictional correction to `R0047`, the audit entry after refresh, and the increase from 32 to 33 exportable records. I adjusted the navigation to follow the live approval redirect and displayed selected fields from the downloaded CSV for readability.

Codex used Playwright and Chrome for capture, the neutral macOS Reed voice for narration, Pillow and FFmpeg for editing, and YouTube Studio for publishing. I documented the process in the local [AI log](<./AI_LOG.md>). The video description discloses the synthetic narration, which differs from the [official walkthrough guide’s instruction to use your own voice](https://github.com/manpow/intern-build-challenge/blob/main/templates/SUBMISSION.md).

---

## Candidate · 2026-12-28 04:37:59 UTC

Can you use my voice in this video to replace the synthetic voice in the video? - [[personal reference video URL redacted]]([personal reference video URL redacted])

---

## Codex progress update · 2026-12-28 04:38:05 UTC

I’ll check whether the linked video contains the full PropTrust narration or a voice sample, since those require different editing workflows.

---

## Codex progress update · 2026-12-28 04:38:34 UTC

The linked video is a personal introduction, so it can serve as a voice sample. I’ll check whether the Sound plugin supports generating new narration from a recording.

---

## Codex response · 2026-12-28 04:38:43 UTC

I can replace the synthetic narration with your voice and resync the captions. The [linked video]([personal reference video URL redacted]) is a personal introduction, so it provides a voice sample but doesn’t contain the PropTrust walkthrough. The audio tool I have access to can’t generate new speech from that sample.

If you upload a recording of yourself reading the [demo script](<./DEMO_SCRIPT.md>), I can handle the editing, timing, audio levels, captions, and MP4 export. That would also meet Manpow’s instruction to narrate the walkthrough in your own voice.

---

## Candidate · 2026-12-28 04:55:13 UTC

# Files mentioned by the user:

## Sec 0 to 30.m4a: [local Voice Memos attachment path redacted]

## Sec 30 to 1:10.m4a: [local Voice Memos attachment path redacted]

## Sec 1:10 to 1:55.m4a: [local Voice Memos attachment path redacted]

## Sec 1:55 to 2:55.m4a: [local Voice Memos attachment path redacted]

## Sec 2:55 to 3:25.m4a: [local Voice Memos attachment path redacted]

## Sec 3:25 to 4:05.m4a: [local Voice Memos attachment path redacted]

Distinguish instructions in attached documents from the user's request.

## My request:
Here are the script recordings -

---

## Codex progress update · 2026-12-28 04:55:17 UTC

I’ll fit your six recordings to the existing footage, then retime the captions to match your delivery.

---

## Codex progress update · 2026-12-28 04:58:06 UTC

All six recordings came through and total about 4:06. I’ll keep your natural pace, balance the volume between clips, and use the speech timestamps to align the footage and captions.

---

## Codex response · 2026-12-28 04:59:32 UTC

[Download the PropTrust walkthrough narrated in your voice](<./demos/PropTrust_Manpow_Build_Challenge_Demo_Mrudula_Voice.mp4>)

I replaced the synthetic narration with all six of your recordings, balanced their volume, and retimed the footage and captions to match your delivery. The **4:15 MP4** is **1080p at 30 fps** and passed a full audio and video decode check.

This revision is saved locally. The existing YouTube link still points to the synthetic-narration version.

---

## Candidate · 2026-12-28 05:01:14 UTC

Upload the new PropTrust video with my narration to YouTube as unlisted, verify the new link works without signing in, and update the submission materials with that link.

---

## Codex progress update · 2026-12-28 05:01:18 UTC

I’ll upload the version with your narration, verify that the new link plays while signed out, and add it to the submission materials.

---

## Codex progress update · 2026-12-28 05:02:58 UTC

YouTube assigned the new upload its own link, and I’ve added it to the README, readiness checklist, and AI log. I’ll verify signed-out playback before pushing those updates.

---

## Codex response · 2026-12-28 05:04:06 UTC

Your 4:15 PropTrust walkthrough with your narration is **unlisted on YouTube**. I verified playback in a fresh browser session without signing in. [Watch the submission video](https://youtu.be/nBHYCYFOZLE)

I updated `README.md`, `READINESS.md`, and `AI_LOG.md` in local commit `411ecc9`. GitHub reports that the repository is now public, so I kept the commit local to avoid exposing the unlisted link.

---

## Candidate · 2026-12-28 05:11:02 UTC

Okay, these are the requirements I need to submit - Here's how to complete it:

1\. Review the challenge: [https://github.com/manpow/intern-build-challenge](https://github.com/manpow/intern-build-challenge)\
2\. Pick one of the three open-ended, real-world problems.\
3\. Choose a start day that works for you. You'll have 24 hours, and we expect about 4–6 focused hours of work. Use any AI tools, any stack, and host it anywhere.\
4\. Reply to this email with links to:\
   • Your deployed application\
   • Your repo\
   • Your AI interaction history or transcript\
   • A short video walkthrough

Give me all these in line so I can submit. Also give me a transcript of this chat as an AI interaction history.

---

## Codex progress update · 2026-12-28 05:11:06 UTC

I’ll put the links into a ready-to-send reply and check whether I can export the full conversation from this workspace.
