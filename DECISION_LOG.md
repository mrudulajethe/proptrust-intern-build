# Decision Log

## The user and the problem, in my own words

A property operations analyst receives conflicting listings from five feeds. Success means knowing which candidate properties are safe to export and tracing each selected value back to its evidence.

## Five decisions I made

1. **Product.** Give reviewers a queue with source comparisons instead of silently choosing the latest or most common assertion. A listing date may describe a separate listing.
2. **Identity.** Compare normalized location and unit information. Supplied IDs crossed distinct addresses and fuzzy matching could merge neighboring properties.
3. **Storage.** Preserve original bytes and immutable JSONB rows alongside canonical values. Overwriting the source would prevent later investigation.
4. **Measurement.** Count affected source rows separately from findings and eligible candidates. Rejecting a record cannot improve input quality by removing it from the denominator.
5. **Hosting.** The initial Railway plan changed to a Render Blueprint to configure one container, a managed database and private runtime connection in the same file. A separate frontend service adds deployment work. Local disk persistence alone would not demonstrate survival across redeploys.

## Assumptions

Assume US residential addresses, USD, square feet and explicitly confirmed conventions for ambiguous dates. Another country or feed needs its own parsing and validation policy. Suspicious extremes remain reviewable.

## What I cut

No fuzzy matching, address API, cross-import master database or production accounts. The assessment prioritizes one traceable workflow with synthetic data.

## What broke

The local sandbox blocked PostgreSQL shared memory and socket access. An isolated project cluster and authorized local execution enabled database testing. Initial scoring penalized display formatting. The rule was corrected and a clean-input regression test added. The Blueprint API could not read the private repo. The signed-in Render dashboard loaded it and completed the deployment. The public demo accepts only the original sample CSV to limit data exposure. Run other synthetic files locally. One Starlette test-client deprecation warning remains.

## Hosting and cost

The [live demo](https://proptrust-demo.onrender.com/) uses free Render web and PostgreSQL 18 plans ($0/month while both remain on the free tier). The database expires January 27, 2027 at 03:50 UTC unless upgraded. At 1,000 concurrent users, synchronous uploads, per-finding writes and full-batch reads would likely become bottlenecks.

## If I had one more week

1. Establish reviewer identity and retention controls first, so each subsequent decision is attributable.
2. Allow partial group separation so one mismatch need not undo an otherwise useful group.
3. Measure large imports before optimizing writes and reads, since no load test establishes the bottleneck yet.
