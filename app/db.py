import os
from datetime import datetime

from dotenv import load_dotenv
from sqlalchemy import DateTime, ForeignKey, UniqueConstraint, create_engine, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.orm import Mapped as M
from sqlalchemy.orm import mapped_column as col
from sqlalchemy.orm import sessionmaker

load_dotenv()
url = (
    os.environ["DATABASE_URL"]
    .replace("postgres://", "postgresql://", 1)
    .replace("postgresql://", "postgresql+psycopg://", 1)
)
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
    rules: M[str] = col(default="1.1")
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
    with engine.begin() as conn:
        conn.exec_driver_sql("SELECT pg_advisory_xact_lock(7352241)")
        Base.metadata.create_all(conn)
        conn.exec_driver_sql(
            """CREATE OR REPLACE FUNCTION immutable_row() RETURNS trigger
        LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'Immutable evidence'; END $$"""
        )
        for table, operations in [
            ("raw_records", "UPDATE OR DELETE"),
            ("audit_events", "UPDATE OR DELETE"),
            ("imports", "UPDATE OF content, checksum, owner, convention, rules"),
        ]:
            conn.exec_driver_sql(
                f"""CREATE OR REPLACE TRIGGER protect BEFORE {operations}
                ON {table} FOR EACH ROW EXECUTE FUNCTION immutable_row()"""
            )
