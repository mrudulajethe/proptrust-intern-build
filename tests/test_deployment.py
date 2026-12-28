import pytest
from sqlalchemy import text

from app import main
from app.config import postgres_url
from app.db import Batch, Session, init_db


@pytest.mark.parametrize(
    "dsn",
    [
        "",
        "sqlite:///tmp.db",
        "postgresql:///db?host=/tmp",
        "postgresql://user:hidden@localhost/db",
        "postgresql://user:hidden@127.0.0.1/db",
        "postgresql://user:hidden@remote/db?host=/tmp",
    ],
)
def test_production_requires_remote_postgres(dsn):
    with pytest.raises(RuntimeError) as exc:
        postgres_url(dsn, True)
    assert "hidden" not in str(exc.value)


def test_managed_url():
    url = postgres_url(
        "postgres://app:example%40pass@db.internal/db?sslmode=require", True
    )
    assert url.drivername == "postgresql+psycopg" and url.query["sslmode"] == "require"
    assert url.password == "example@pass"


def test_synthetic_demo(client, monkeypatch):
    monkeypatch.setattr(main, "SYNTHETIC_ONLY", True)
    monkeypatch.setattr(main, "SECURE_COOKIE", True)
    client.base_url = "https://testserver"
    response = client.get("/")
    cookie = response.headers["set-cookie"].lower()
    assert all(x in cookie for x in ("secure", "httponly", "samesite=strict"))
    with Session() as db:
        total = db.query(Batch).count()
    assert (
        "accepts only"
        in client.post(
            "/import", files={"file": ("messy-properties.csv", b"random")}
        ).text
    )
    with Session() as db:
        assert total == db.query(Batch).count()
    assert "187 original" in client.post("/import", data={"sample": True}).text


def test_repeat_startup():
    init_db()
    init_db()
    with Session() as db:
        assert db.execute(
            text("SELECT version FROM proptrust_schema")
        ).scalars().all() == [1]
        assert (
            db.scalar(
                text(
                    """SELECT count(*) FROM pg_trigger WHERE tgname='protect'
        AND tgrelid IN ('raw_records'::regclass,'audit_events'::regclass,'imports'::regclass)
        AND tgenabled='O'"""
                )
            )
            == 3
        )
