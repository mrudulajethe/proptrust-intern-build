"""Independent acceptance matrix in REVIEW.md. Exercise real PostgreSQL transactions."""

import csv
import io
import os
import subprocess
import sys
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Event as Signal

import pytest
from sqlalchemy import select

from app import ingest as ingestion
from app.db import Batch, Event, Raw, Session, init_db
from app.rules import BOUNDS
from app.workflow import decide, export, inventory, snapshot

FILE = (Path(__file__).parent / "fixtures/adversarial.csv").read_bytes()
ROWS = {r["record_id"]: r for r in csv.DictReader(io.StringIO(FILE.decode()))}


@pytest.fixture(scope="module", autouse=True)
def schema():
    init_db()


def payload(*ids, **changes):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=ROWS["U1"])
    writer.writeheader()
    for i in ids:
        writer.writerow(ROWS[i] | changes)
    return buf.getvalue().encode()


def load(db, *ids, content=None, owner=None, repeat=False):
    bid = ingestion.ingest(
        owner or uuid.uuid4().hex,
        "audit.csv",
        content if content is not None else payload(*ids),
        False,
        repeat,
    )
    return db.get(Batch, bid)


def trusted(db, b):
    return list(csv.DictReader(io.StringIO(export(inventory(db, b)))))


def act(db, b, p, action="approve", reason="Fixture verified", **edits):
    decide(db, b, p, action, edits, reason, "reviewer")
    db.flush()


def test_t01_units():
    with Session() as db:
        b = load(db, "U1", "U2")
        assert {x["address"] for x in trusted(db, b)} == {
            "10 OAK ST UNIT 1",
            "10 OAK ST UNIT 2",
        }


def test_t02_bridge():
    with Session() as db:
        b = load(db, "U1", "U0", "U2")
        assert not trusted(db, b)
        for p, raws, _, _ in inventory(db, b):
            if {"U1", "U2"} <= {r.external for r in raws}:
                with pytest.raises(ValueError):
                    act(db, b, p, address="10 Oak St Unit 1")


def test_t03_compact_unit():
    with Session() as db:
        b = load(db, "A1", "A2")
        assert len(inventory(db, b)) == 1
        assert trusted(db, b)[0]["record_ids"] == "A1|A2"


def test_t04_street_required():
    with Session() as db:
        b = load(db, "B1", "B2")
        assert not trusted(db, b)
        with pytest.raises(ValueError):
            act(db, b, inventory(db, b)[0][0])


def test_t05_price():
    with Session() as db:
        b = load(db, "P1", "P2")
        p, raws, _, _ = inventory(db, b)[0]
        assert p.fields["list_price"] is None and not trusted(db, b)
        with pytest.raises(ValueError):
            act(db, b, p)
        act(db, b, p, list_price="330000")
        assert p.lineage["list_price"] == [raws[1].id]
        assert trusted(db, b)[0]["record_ids"] == "P1|P2"


@pytest.mark.parametrize("record", ["D1", "D2", "N1", "N2"])
def test_t06_t07_invalid(record):
    with Session() as db:
        b = load(db, record)
        assert not trusted(db, b)
        with pytest.raises(ValueError):
            act(db, b, inventory(db, b)[0][0])


def test_t08_extreme():
    with Session() as db:
        b = load(db, "N3")
        p = inventory(db, b)[0][0]
        assert not trusted(db, b)
        with pytest.raises(ValueError):
            act(db, b, p, reason=" ")
        act(db, b, p)
        assert trusted(db, b)[0]["list_price"] == "12.00"


def test_t09_missing():
    with Session() as db:
        b = load(db, "M1")
        assert snapshot(db, b)["findings"] == 3 and snapshot(db, b)["affected"] == 1
        act(db, b, inventory(db, b)[0][0], "reject")
        assert snapshot(db, b)["affected"] == 1 and not trusted(db, b)


def test_t10_original():
    with Session() as db:
        b = load(db, "C1", "C2")
        assert b.content == payload("C1", "C2")
        assert [r.fields for r in inventory(db, b)[0][1]] == [ROWS["C1"], ROWS["C2"]]
        result = trusted(db, b)
        assert (
            len(result) == 1
            and result[0]["zip"] == "02108"
            and result[0]["source_rows"] == "1|2"
        )


def test_t11_unknown_sources():
    with Session() as db:
        b = load(db, "S1", "S2")
        for p, raws, _, _ in inventory(db, b):
            if len(raws) > 1:
                with pytest.raises(ValueError):
                    act(db, b, p, source="West")
        assert not trusted(db, b)


def test_t12_reopen_collision():
    with Session() as db:
        b = load(db, "C1", "P1")
        first, second = [item[0] for item in inventory(db, b)]
        act(db, b, first, "reject")
        act(db, b, second, address=first.fields["address"])
        act(db, b, first, "reopen")
        with pytest.raises(ValueError):
            act(db, b, first)
        assert len(trusted(db, b)) == 1


def test_t13_repeat():
    with Session.begin() as db:
        b = load(db, "C1")
        owner = b.owner
        act(db, b, inventory(db, b)[0][0], "reject")
    with Session() as db:
        with pytest.raises(ValueError):
            load(db, "C1", owner=owner)
        other = load(db, "C1", owner=owner, repeat=True)
        assert other.id != b.id and len(trusted(db, other)) == 1 and not trusted(db, b)


@pytest.mark.parametrize(
    "content",
    [
        payload("P1").replace(b"Elm", b'E"lm'),
        payload("P1") + b'"oops',
        payload("P1") + b"wrong,width",
        payload("P1") + b"\xff",
    ],
    ids=["bare_quote", "unclosed", "width", "encoding"],
)
def test_t14_t15_bad_csv(content):
    with Session() as db:
        b = load(db, content=content)
        assert b.state == "failed" and b.error
        assert db.scalar(select(Raw.id).filter_by(batch=b.id)) is None


def test_t16_quoted():
    note = 'Some "quoted" text,\r\nnext line'
    with Session() as db:
        b = load(db, content=payload("P1", notes=note))
        assert inventory(db, b)[0][1][0].fields["notes"] == note


def test_t17_restart(client):
    result = client.post("/import", files={"file": ("restart.csv", payload("N1"))})
    bid = int(result.url.path.split("/")[-1])
    with Session.begin() as db:
        b = db.get(Batch, bid)
        p = inventory(db, b)[0][0]
        act(db, b, p, list_price="220000", reason="Verified restart price")
        pid = p.id
    code = """from fastapi.testclient import TestClient
from app.main import app
import os
with TestClient(app) as c:
    c.cookies.set('pt',os.environ['TEST_COOKIE'])
    path=os.environ['TEST_PATH']
    assert 'Verified restart price' in c.get(path+'/p/'+os.environ['TEST_PID']).text
    assert '220000.00' in c.get(path+'/export').text
"""
    subprocess.run(
        [sys.executable, "-c", code],
        check=True,
        timeout=30,
        env=dict(
            os.environ,
            TEST_COOKIE=client.cookies["pt"],
            TEST_PATH=result.url.path,
            TEST_PID=str(pid),
        ),
    )


def test_t18_mixed():
    with Session() as db:
        b = load(db, content=FILE)
        assert b.summary["rows"] == 19
        assert sorted(x["record_ids"] for x in trusted(db, b)) == ["A1|A2", "C1|C2"]


def test_t19_concurrent(monkeypatch):
    owner = uuid.uuid4().hex
    entered, release = Signal(), Signal()
    parse = ingestion.parse

    def paused(content):
        entered.set()
        release.wait(5)
        return parse(content)

    monkeypatch.setattr(ingestion, "parse", paused)

    def submit():
        try:
            return ingestion.ingest(owner, "same.csv", payload("C1"), False, False)
        except ValueError as e:
            assert "already" in str(e).lower()
            return None

    with ThreadPoolExecutor(max_workers=2) as pool:
        first = pool.submit(submit)
        assert entered.wait(5)
        second = pool.submit(submit)
        try:
            result = second.result(timeout=10)
        finally:
            release.set()
        assert first.result() and result is None
    with Session() as db:
        assert (
            len(
                db.scalars(
                    select(Batch).filter_by(owner=owner, state="completed")
                ).all()
            )
            == 1
        )


def test_t20_city_case():
    with Session() as db:
        b = load(db, content=payload("C1", "C2").replace(b"Boston", b"BOSTON", 1))
        assert len(trusted(db, b)) == 1


def test_t21_new_warning():
    with Session() as db:
        b = load(db, "C1")
        p = inventory(db, b)[0][0]
        act(db, b, p)
        with pytest.raises(ValueError):
            act(db, b, p, list_price="12")
        act(db, b, p, "save", list_price="12")
        assert not trusted(db, b)
        act(db, b, p)
        assert trusted(db, b)[0]["list_price"] == "12.00"


def test_t22_city():
    with Session() as db:
        b = load(db, content=payload("P1", city="123"))
        assert not trusted(db, b)
        with pytest.raises(ValueError):
            act(db, b, inventory(db, b)[0][0])


@pytest.mark.parametrize(
    "header", [b"", b" ZIP ", b"Z" * 2001], ids=["blank", "duplicate", "oversized"]
)
def test_t23_headers(header):
    with pytest.raises(ValueError):
        ingestion.parse(payload("P1").replace(b"notes", header, 1))


def test_t24_changed_policy(monkeypatch):
    with Session() as db:
        b = load(db, "C1")
        p = inventory(db, b)[0][0]
        act(db, b, p)
        monkeypatch.setitem(BOUNDS, "list_price", (10000, 250000))
        assert not trusted(db, b)


def test_t25_report_policy_change(client, monkeypatch):
    path = client.post("/import", files={"file": ("new.csv", payload("C1"))}).url.path
    monkeypatch.setitem(BOUNDS, "list_price", (10000, 250000))
    assert "300000" not in client.get(path + "/export").text
    assert "1 pending" in client.get(path + "?tab=review").text
    assert "Unusual list price" in client.get(path + "?tab=review").text
    assert "1 affected rows" in client.get(path).text
    with Session() as db:
        assert (
            db.get(Batch, int(path.split("/")[-1])).summary["automatic"]["affected"]
            == 0
        )


def test_t26_split_events():
    with Session() as db:
        b = load(db, "P1", "P2")
        act(db, b, inventory(db, b)[0][0], "split", reason="Distinct listing events")
        for p, *_ in inventory(db, b):
            act(db, b, p)
        assert {x["list_price"] for x in trusted(db, b)} == {"300000.00", "330000.00"}
        assert (
            db.scalar(select(Event).filter_by(batch=b.id, action="split")).reason
            == "Distinct listing events"
        )


def test_t27_source_correction():
    with Session() as db:
        b = load(db, "S1", "S2")
        act(db, b, inventory(db, b)[0][0], "split")
        for i, (p, *_) in enumerate(inventory(db, b)):
            act(db, b, p, source=["West", "East"][i])
        assert {x["record_ids"]: x["source"] for x in trusted(db, b)} == {
            "S1": "West",
            "S2": "East",
        }


@pytest.mark.parametrize("ids", [("U1", "U0", "U2"), ("S1", "S2")])
def test_t28_split_ui(client, ids):
    path = client.post(
        "/import", files={"file": ("review.csv", payload(*ids))}
    ).url.path
    with Session() as db:
        p = inventory(db, db.get(Batch, int(path.split("/")[-1])))[0][0]
    page = client.get(f"{path}/p/{p.id}").text
    assert "Keep all separate" in page
    assert 'value="approve"' not in page and 'value="save"' not in page
