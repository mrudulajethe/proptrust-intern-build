# PropTrust walkthrough

Aim for about four minutes. Read the paragraphs aloud, using the italic directions as silent cues. Open the [public demo](https://proptrust-demo.onrender.com/) in a fresh private window before recording. Let it finish loading. Keep the same window throughout. Have a CSV viewer ready and hide notifications.

## 0:00–0:30 · The analyst’s problem

*Show the import page and the deployed URL.*

Imagine you’re reviewing a home listed at a hundred and forty-seven thousand dollars. Then another feed puts the very same address at twelve hundred dollars. Would you send either price to your team?

That’s the problem I chose for Track 3. I’m going to show you how a property analyst can use PropTrust to investigate that disagreement and still get the rest of the file out the door.

## 0:30–1:10 · Read the import

*Leave date confirmation unchecked. Click **Load sample dataset**. Point to the totals, then **Automatic corrections** and **What needs attention**.*

This is the supplied synthetic file. I’m leaving the date convention unconfirmed because I don’t want the system guessing what an ambiguous date means.

We received 187 rows. Of those, 182 had at least one issue. A single row can have several issues, which is why there are 400 findings. PropTrust resolved 188 automatically.

After grouping possible duplicates, we have 120 candidate properties. Thirty-two can go straight to export. The other 88 need a decision. Let’s look at one.

## 1:10–1:55 · Investigate a price dispute

*Open **Review queue**. Search for `2765 Walnut`, click **Review**, then **Original rows**. Point to the four price entries.*

Here’s that house on Walnut Drive. Three sources agree on a hundred and forty-seven thousand dollars. The manual entry says twelve hundred. The listing dates differ, too.

One decision I’m proud of is keeping those two questions separate. Do the rows describe the same home? And which values can we trust? Even if the address matches, three sources might have copied the same error.

I deliberately left out fuzzy matching. Two apartments in the same building can have nearly identical addresses. I’d rather ask for a review than accidentally combine them. I’ll leave this price dispute open.

## 1:55–2:55 · Resolve a record and prove what changed

*Return to **Review queue**. Replace the search with `R0047`. Click **Search**, then **Review**. Show the missing Bedrooms field.*

Here’s a different problem at 6744 Poplar Lane. The bedroom count is missing. The analyst can save an edit for later, reject the property or approve it once it passes validation.

For this demonstration, let’s assume a fictional follow-up confirms three bedrooms. That number is an example I’m supplying. It didn’t come from the original file.

*Enter `3` in **Bedrooms**. In **Decision reason**, type `Synthetic demo only — fictional follow-up confirms 3 bedrooms.` Click **Approve**.*

Now I’ll refresh and check what persisted.

*Open **Clean records**, search for `R0047`, click **Inspect** and refresh. Show **Original rows**, then expand the reviewer entry under **Audit history**.*

The approved property has three bedrooms. The original row still has a blank. Here’s the reason I entered, alongside the time and the before-and-after values. Another reviewer can see exactly where that number came from.

## 2:55–3:25 · Export the trusted records

*Return to **Clean records**. Click **Export all 33 · CSV**. Open the download and find `R0047`.*

We now have 87 properties waiting for review and 33 ready to export. That’s one more than we started with. Here’s R0047 in the downloaded file with three bedrooms and an approved status. The Walnut Drive dispute is still open, so that property stays out. The analyst can share this file while the investigation continues.

## 3:25–4:05 · What AI got wrong and what comes next

*Return to the overview. Keep the report visible.*

One mistake surfaced during an early browser check. The AI-generated scoring logic gave the entire sample a zero percent pass rate. It was counting changes like adding decimal places to a price or capitalizing an address as defects.

The fix was to keep those changes visible in the history and stop penalizing them. A regression test now checks that a clean record stays clean.

My next priority would be reviewer accounts. Today the demo remembers a browser workspace. Before a team relied on these approvals, I’d want them to know exactly who made each decision.
