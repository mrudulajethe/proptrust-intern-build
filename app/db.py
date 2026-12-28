import os
from datetime import datetime

from sqlalchemy import (
    DateTime,
    ForeignKey,
    UniqueConstraint,
    create_engine,
    func,
    inspect,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.orm import Mapped as M
from sqlalchemy.orm import mapped_column as col
from sqlalchemy.orm import sessionmaker

from .config import PRODUCTION, postgres_url

url = postgres_url(os.getenv("DATABASE_URL"), PRODUCTION)
engine = create_engine(url, pool_pre_ping=True, hide_parameters=True)
Session = sessionmaker(engine, expire_on_commit=False)


class Base(DeclarativeBase):
    type_annotation_map = {dict: JSONB, list: JSONB}
    id: M[int] = col(primary_key=True)
    created: M[datetime] = col(DateTime(timezone=True), server_default=func.now())


def fk(table):
    return col(ForeignKey(table + ".id"), index=True)


class Batch(Base):
    __tablename__ = "imports"
    owner: M[str] = col(index=True)
    name: M[str]
    content: M[bytes] = col(deferred=True)
    checksum: M[str]
    state: M[str] = col(default="processing")
    error: M[str] = col(default="")
    convention: M[bool]
    rules: M[str] = col(default="1.2")
    summary: M[dict] = col(default=dict)


class Raw(Base):
    __tablename__ = "raw_records"
    __table_args__ = (UniqueConstraint("batch", "number"),)
    batch: M[int] = fk("imports")
    number: M[int]
    source: M[str]
    external: M[str]
    fields: M[dict]


class Property(Base):
    __tablename__ = "properties"
    batch: M[int] = fk("imports")
    fields: M[dict]
    lineage: M[dict]
    status: M[str]
    identity: M[str] = col(index=False)
    version: M[int] = col(default=1)
    __mapper_args__ = {"version_id_col": version}


class Link(Base):
    __tablename__ = "property_sources"
    prop: M[int] = fk("properties")
    raw: M[int] = fk("raw_records")
    normalized: M[dict]
    active: M[bool] = col(default=True)


class Issue(Base):
    __tablename__ = "issues"
    prop: M[int] = fk("properties")
    code: M[str]
    severity: M[str]
    field: M[str]
    detail: M[str]
    state: M[str] = col(default="open")


class Affected(Base):
    __tablename__ = "issue_records"
    issue: M[int] = fk("issues")
    raw: M[int] = fk("raw_records")


class Event(Base):
    __tablename__ = "audit_events"
    batch: M[int] = fk("imports")
    prop: M[int] = fk("properties")
    sources: M[list]
    actor: M[str]
    action: M[str]
    before: M[dict]
    after: M[dict]
    reason: M[str]


def init_db():
    """Serialize the baseline installation and reject unsupported schema versions."""

    with engine.begin() as conn:
        conn.exec_driver_sql("SET LOCAL lock_timeout = '15s'")
        conn.exec_driver_sql("SELECT pg_advisory_xact_lock(7352241)")
        conn.exec_driver_sql(
            """CREATE TABLE IF NOT EXISTS proptrust_schema (
            singleton boolean PRIMARY KEY DEFAULT true CHECK (singleton),
            version integer NOT NULL
        )"""
        )
        version = conn.exec_driver_sql(
            "SELECT version FROM proptrust_schema"
        ).scalar_one_or_none()
        if version not in (None, 1):
            raise RuntimeError("Unsupported PropTrust schema revision")
        if version is None:
            Base.metadata.create_all(conn)
        # Earlier development databases had the same tables but no version marker.
        inspector = inspect(conn)
        for table in Base.metadata.sorted_tables:
            if not inspector.has_table(table.name) or set(table.columns.keys()) != {
                c["name"] for c in inspector.get_columns(table.name)
            }:
                raise RuntimeError(
                    f"Schema drift in {table.name}. Apply a reviewed migration."
                )
        if version == 1:
            protected = conn.exec_driver_sql(
                """SELECT count(*) FROM pg_trigger
                WHERE tgname='protect' AND tgenabled IN ('O','A')
                AND tgrelid IN ('raw_records'::regclass,'audit_events'::regclass,'imports'::regclass)
                AND tgfoid='proptrust_immutable_row()'::regprocedure"""
            ).scalar_one()
            if protected != 3:
                raise RuntimeError(
                    "Missing evidence protection. Check database migrations."
                )
            return
        conn.exec_driver_sql(
            """CREATE OR REPLACE FUNCTION proptrust_immutable_row() RETURNS trigger
        LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'Immutable evidence'; END $$"""
        )
        for table, operations in [
            ("raw_records", "UPDATE OR DELETE"),
            ("audit_events", "UPDATE OR DELETE"),
            ("imports", "UPDATE OF content, checksum, owner, convention, rules"),
        ]:
            conn.exec_driver_sql(
                f"""CREATE OR REPLACE TRIGGER protect BEFORE {operations}
                ON {table} FOR EACH ROW EXECUTE FUNCTION proptrust_immutable_row()"""
            )
        conn.exec_driver_sql("INSERT INTO proptrust_schema(version) VALUES (1)")
