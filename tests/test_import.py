from sqlalchemy import select

from app.db import Batch, Raw, Session


def test_ingest(client):
    assert client.get("/health").json() == {"status": "ok"}
    r = client.post("/import", data={"sample": "true"})
    assert r.status_code == 200
    bid = int(r.history[0].headers["location"].split("/")[-1])
    with Session() as db:
        rows = db.scalars(select(Raw).filter_by(batch=bid).order_by(Raw.number)).all()
        assert len(rows) == 187 and rows[1].fields["city"] == "Fort Worth "
    client.post("/import", files={"file": ("bad.csv", b"id,name\n1,x")})
    with Session() as db:
        b = db.get(Batch, bid)
        assert b.state == "completed"
        failed = db.scalar(select(Batch).filter_by(owner=b.owner, state="failed"))
        assert "Missing headers" in failed.error
        assert not db.scalar(select(Raw.id).filter_by(batch=failed.id))


def test_seed_report(client):
    from app.workflow import inventory

    r = client.post("/import", data={"sample": "true"})
    with Session() as db:
        b = db.get(Batch, int(r.url.path.split("/")[-1]))
        counts = b.summary["initial"]["counts"]
        assert counts["duplicate"] == 30 and counts["ambiguous_date"] == 39
        assert (
            counts["conflict_list_price"] == 8 and counts["conflict_listed_date"] == 30
        )
        assert counts["invalid_zip"] == 15 and counts["missing_zip"] == 12
        rows = inventory(db, b)
        assert len(rows) == 120 and sum(x[-1] for x in rows) == 32
        print("Seed measurements", b.summary)
    assert "Already imported" in client.post("/import", data={"sample": "true"}).text


def test_processing_failure(client, monkeypatch):
    from app import workflow

    def fail(db, b, raws):
        db.flush()
        raise RuntimeError("interrupted")

    monkeypatch.setattr(workflow, "process", fail)
    import pytest

    with pytest.raises(RuntimeError):
        client.post("/import", data={"sample": "true"})
    with Session() as db:
        last = db.scalar(
            select(Batch)
            .filter_by(state="failed", name="messy-properties.csv")
            .order_by(Batch.id.desc())
        )
        assert last and not db.scalar(select(Raw.id).filter_by(batch=last.id))
