"""Exercise the HTML workflow through actual forms, stored evidence and CSV downloads."""

import csv
import io
import re
from collections import Counter
from pathlib import Path

from sqlalchemy import select

from app.db import Affected, Batch, Issue, Property, Raw, Session
from app.presentation import label

SAMPLE = Path("tests/fixtures/adversarial.csv").read_bytes()


def submit(client, data=SAMPLE):
    return client.post("/import", files={"file": ("manager.csv", data)})


def action(client, path, name, **edits):
    html = client.get(path).text
    version = re.search(r'name="version" value="(\d+)"', html)[1]
    assert f'value="{name}"' in html
    return client.post(
        path, data=dict(version=version, action=name, reason="UI test", **edits)
    )


def test_dashboard_reconciles(client):
    response = submit(client)
    path = response.url.path
    html = response.text
    with Session() as db:
        b = db.get(Batch, int(path.split("/")[-1]))
        rows = db.scalars(select(Raw).filter_by(batch=b.id)).all()
        props = db.scalars(select(Property).filter_by(batch=b.id)).all()
        all_issues = db.scalars(
            select(Issue)
            .join(Property, Property.id == Issue.prop)
            .where(Property.batch == b.id)
        ).all()
        counts = Counter(f.code for f in all_issues)
        open_counts = Counter(f.code for f in all_issues if f.state == "open")
        for stage, tally in [("initial", counts), ("automatic", open_counts)]:
            ids = [f.id for f in all_issues if stage == "initial" or f.state == "open"]
            affected = set(
                db.scalars(select(Affected.raw).where(Affected.issue.in_(ids)))
            )
            assert b.summary[stage] == dict(
                counts=dict(tally), findings=len(ids), affected=len(affected)
            )
            assert f"{len(affected)} affected rows · {len(ids)} findings" in html
            assert f"{round(100*(1-len(affected)/len(rows)),1)}%" in html
        cards = [int(n) for n in re.findall("<strong>([0-9]+)</strong>", html)]
        assert cards == [
            len(rows),
            b.summary["initial"]["affected"],
            sum(p.status == "review" for p in props),
            sum(p.status == "ready" for p in props),
        ]
        assert f"{counts['duplicate']} duplicate groups" in html
        assert (
            f"{sum(counts.values())-sum(open_counts.values())} of {sum(counts.values())}"
            in html
        )
        assert sum(s["rows"] for s in b.summary["sources"].values()) == len(rows)
        for name, stats in b.summary["sources"].items():
            source_rows = [
                r for r in rows if (r.source.strip() or "Unspecified") == name
            ]
            attributed = set(
                db.scalars(
                    select(Affected.raw)
                    .join(Issue, Issue.id == Affected.issue)
                    .where(
                        Affected.raw.in_([r.id for r in source_rows]),
                        Issue.severity != "conflict",
                    )
                )
            )
            assert stats == {"rows": len(source_rows), "affected": len(attributed)}
            assert (
                f"<td>{name}</td><td>{len(source_rows)}</td><td>{len(attributed)}</td>"
                in html
            )
        for code, n in counts.items():
            assert (
                label(code) in html
                and f"<td>{n}</td><td>{open_counts[code]}</td><td>{open_counts[code]}</td>"
                in html
            )
        exported = list(csv.DictReader(io.StringIO(client.get(path + "/export").text)))
        assert {int(row["property_id"]) for row in exported} == {
            p.id for p in props if p.status == "ready"
        }


def test_controls_and_errors(client):
    assert "No imports yet" in client.get("/").text
    assert 'role="alert"' in submit(client, b"bad,headers").text
    path = submit(client).url.path
    invalid = client.get(path + "?tab=review&issue=invalid_list_price").text
    invalid_path = re.search(r'href="(/b/\d+/p/\d+)"', invalid)[1]
    assert "positive USD amount" in client.get(invalid_path).text
    assert "No rejected properties" in client.get(path + "?tab=rejected").text
    assert (
        "Clear search and filters"
        in client.get(path + "?tab=review&q=unlistedroad").text
    )
    review = client.get(path + "?tab=review&issue=conflict_list_price&q=Elm").text
    assert "1 result ·" in review
    detail = re.search(r'href="(/b/\d+/p/\d+)"', review)[1]
    assert 'data-value="330000.00"' in client.get(detail).text
    bad = action(client, detail, "approve", list_price="bad-price").text
    assert (
        'role="alert"' in bad
        and 'value="bad-price"' in bad
        and 'value="UI test"' in bad
    )
    assert (
        "Saved for review" in action(client, detail, "save", list_price="330000").text
    )
    assert "Approved" in action(client, detail, "approve").text
    assert "3 ready" in client.get(path + "?tab=clean").text
    assert "Rejected" in action(client, detail, "reject").text
    assert "330000.00" not in client.get(path + "/export").text
    assert "Reopened" in action(client, detail, "reopen").text
    assert "Separated" in action(client, detail, "split").text
    assert "13 properties after grouping" in client.get(path).text


def test_sample_pagination(client):
    path = client.post("/import", data={"sample": "true"}).url.path
    page1 = client.get(path + "?tab=review").text
    page2 = client.get(path + "?tab=review&page=2").text
    assert "Next →" in page1 and "← Previous" in page2
    ids = lambda h: set(re.findall(r'/p/(\d+)"', h))
    assert len(ids(page1)) == 15 and ids(page1).isdisjoint(ids(page2))
    assert "No matching properties" in client.get(path + "?tab=clean&q=abcdefg").text
