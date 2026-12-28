import csv
import io
import uuid

import pytest
from sqlalchemy import select
from test_rules import BASE

from app.db import Batch, Event, Session
from app.ingest import ingest
from app.workflow import decide, export, inventory


def batch(*rows):
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=BASE.keys())
    writer.writeheader()
    writer.writerows([BASE | r for r in rows])
    return ingest(
        uuid.uuid4().hex, "test.csv", output.getvalue().encode(), False, False
    )


def test_exact():
    bid = batch({}, dict(source="B", beds="", address="51 River Road"))
    with Session() as db:
        data = inventory(db, db.get(Batch, bid))
        assert len(data) == 1 and len(data[0][1]) == 2 and data[0][-1]
        assert len(export(data).splitlines()) == 2


def test_conflict():
    bid = batch({}, dict(source="B", list_price="270000"))
    with Session.begin() as db:
        b = db.get(Batch, bid)
        data = inventory(db, b)
        assert len(export(data).splitlines()) == 1
        p = data[0][0]
        assert p.fields["list_price"] is None
        with pytest.raises(ValueError):
            decide(db, b, p, "approve", {}, "verified", "test")
        decide(db, b, p, "approve", {"list_price": "270000"}, "verified B", "test")
    with Session() as db:
        data = inventory(db, db.get(Batch, bid))
        assert "270000.00" in export(data)
        assert (
            db.scalar(select(Event).filter_by(batch=bid, action="approve")).reason
            == "verified B"
        )


def test_reject():
    bid = batch(dict(list_price="-1"))
    with Session.begin() as db:
        b = db.get(Batch, bid)
        p = inventory(db, b)[0][0]
        with pytest.raises(ValueError):
            decide(db, b, p, "approve", {}, "override", "test")
        decide(db, b, p, "reject", {}, "bad price", "test")
    with Session() as db:
        assert len(export(inventory(db, db.get(Batch, bid))).splitlines()) == 1


def test_clean_score():
    with Session() as db:
        b = db.get(Batch, batch({}))
        assert b.summary["initial"]["affected"] == 0


def test_metrics_and_reopen():
    from app.workflow import snapshot

    bid = batch(dict(beds="", baths="", zip=""))
    with Session.begin() as db:
        b = db.get(Batch, bid)
        assert (
            b.summary["initial"]["affected"] == 1
            and b.summary["initial"]["findings"] == 3
        )
        p = inventory(db, b)[0][0]
        decide(db, b, p, "reject", {}, "missing fields", "test")
        db.flush()
        assert snapshot(db, b)["affected"] == 1
        decide(db, b, p, "reopen", {}, "review again", "test")
        assert snapshot(db, b)["findings"] == 3


def test_split(client):
    bid = batch({"source": "A"}, {"source": "B", "list_price": "12"})
    with Session.begin() as db:
        b = db.get(Batch, bid)
        decide(db, b, inventory(db, b)[0][0], "split", {}, "Separate listings", "test")
        data = inventory(db, b)
        assert len(data) == 2 and all(not x[-1] for x in data)


def test_http(client):
    import re

    from fastapi.testclient import TestClient

    from app.db import Property, Raw
    from app.main import app

    f = io.StringIO()
    w = csv.DictWriter(f, fieldnames=BASE)
    w.writeheader()
    w.writerow(BASE | dict(list_price="-1"))
    result = client.post("/import", files={"file": ("fresh.csv", f.getvalue())})
    url = result.url.path
    assert "Import overview" in result.text
    review = client.get(url + "?tab=review&issue=invalid_list_price")
    path = re.search(r'href="(/b/\d+/p/\d+)"', review.text)[1]
    page = client.get(path).text
    version = re.search(r'name="version" value="(\d+)"', page)[1]
    assert "Source comparison" in page
    assert len(client.get(url + "/export").text.splitlines()) == 1
    form = dict(
        action="approve",
        reason="Confirmed with synthetic fixture",
        version=version,
        list_price="100000",
    )
    assert "Approved" in client.post(path, data=form).text
    assert "record changed" in client.post(path, data=form).text
    assert "Confirmed with synthetic fixture" in client.get(path).text
    assert "100000.00" in client.get(url + "/export").text
    with TestClient(app) as other:
        assert other.get(url + "/export").status_code == 404
    with Session() as db:
        raw = db.scalar(select(Raw).filter_by(batch=int(url.split("/")[-1])))
        assert raw.fields["list_price"] == "-1"


def test_immutable():
    from sqlalchemy.exc import DBAPIError

    from app.db import Raw

    with pytest.raises(DBAPIError, match="Immutable evidence"):
        with Session.begin() as db:
            db.scalar(select(Raw).filter_by(batch=batch({}))).source = "new"


def test_malformed():
    from app.ingest import parse

    for content in (
        b"",
        b"not,csv\n1",
        b"\xff",
        b'address,city,state,list_price,sqft,property_type,source\n"unterminated',
    ):
        with pytest.raises(ValueError):
            parse(content)


def test_audit_rollback(monkeypatch):
    from app import workflow

    bid = batch(dict(beds=""))

    def unavailable(*args):
        raise RuntimeError("audit unavailable")

    monkeypatch.setattr(workflow, "event", unavailable)
    with pytest.raises(RuntimeError, match="audit unavailable"):
        with Session.begin() as db:
            b = db.get(Batch, bid)
            decide(
                db,
                b,
                inventory(db, b)[0][0],
                "approve",
                {"beds": "3"},
                "verified",
                "test",
            )
    with Session() as db:
        p = inventory(db, db.get(Batch, bid))[0][0]
        assert p.fields["beds"] is None and p.status == "review"


def test_warning_approval():
    bid = batch(dict(list_price="12"))
    with Session.begin() as db:
        b = db.get(Batch, bid)
        p = inventory(db, b)[0][0]
        with pytest.raises(ValueError):
            decide(db, b, p, "approve", {}, " ", "test")
        decide(db, b, p, "approve", {}, "Verified unusual transaction", "test")
        assert "12.00" in export(inventory(db, b))


def test_zip_recovery():
    bid = batch({}, dict(zip="", source="B"))
    with Session() as db:
        p, _, _, ok = inventory(db, db.get(Batch, bid))[0]
        assert ok and p.fields["zip"] == "02110" and len(p.lineage["zip"]) == 1
