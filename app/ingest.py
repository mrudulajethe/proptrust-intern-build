import csv
import hashlib
import io
import os

from sqlalchemy import select, text

from .db import Batch, Raw, Session

LIMIT = int(os.getenv("MAX_BYTES", 5242880))
ROWS = int(os.getenv("MAX_ROWS", 5000))
REQUIRED = set("address city state list_price sqft property_type source".split())
COLUMNS = "record_id id address city state zip property_type beds baths sqft year_built lot_sqft list_price arv_estimate repair_estimate rent_estimate_monthly days_listed status source listed_date".split()


def validate_quotes(text):
    """csv.reader(strict=True) still accepts bare quotes inside unquoted fields."""
    quoted = False
    at_start = True
    i = 0
    while i < len(text):
        char = text[i]
        if char == '"':
            if quoted and text.startswith('""', i):
                i += 2
                continue
            if not quoted and not at_start:
                raise ValueError("Unexpected quote inside an unquoted CSV field.")
            quoted = not quoted
        at_start = not quoted and char in ",\r\n"
        i += 1


def parse(content):
    if not content or len(content) > LIMIT or b"\x00" in content:
        raise ValueError("Empty, oversized or binary file.")
    try:
        decoded = content.decode("utf-8-sig")
        validate_quotes(decoded)
        reader = csv.reader(io.StringIO(decoded, newline=""), strict=True)
        original = next(reader, [])
        if any(len(h) > 2000 for h in original):
            raise ValueError("Header fields cannot exceed 2,000 characters.")
        headers = [s.strip().lower() for s in original]
        if REQUIRED - set(headers):
            raise ValueError(
                "Missing headers: " + ", ".join(sorted(REQUIRED - set(headers)))
            )
        if not all(headers) or len(headers) != len(set(headers)) or len(headers) > 100:
            raise ValueError("Use unique nonblank headers (up to 100 columns).")
        rows = []
        for i, values in enumerate(reader, 1):
            if len(values) != len(headers):
                raise ValueError(
                    f"Wrong column count in record {i}. Check delimiters and quoting."
                )
            if i > ROWS or max(map(len, values)) > 2000:
                raise ValueError(
                    f"Limit: {ROWS} records and 2,000 characters per field."
                )
            rows.append(dict(zip(headers, values)))
        if not rows:
            raise ValueError("The CSV contains no records.")
        return rows, sorted(set(headers) - set(COLUMNS))
    except (UnicodeError, csv.Error) as exc:
        raise ValueError("Expected a UTF-8 CSV with correctly quoted fields.") from exc


def ingest(owner, name, content, convention, repeat):
    if len(content) > LIMIT:
        raise ValueError("File exceeds the upload limit.")
    checksum = hashlib.sha256(content).hexdigest()
    with Session.begin() as db:
        # Serialize the check and reservation, not unrelated files or workspaces.
        db.execute(
            text("SELECT pg_advisory_xact_lock(hashtextextended(:key, 0))"),
            {"key": owner + ":" + checksum},
        )
        if not repeat and db.scalar(
            select(Batch.id)
            .filter_by(owner=owner, checksum=checksum)
            .where(Batch.state.in_(["processing", "completed"]))
        ):
            raise ValueError(
                "Already imported or processing. Confirm repeat import to create a separate batch."
            )
        b = Batch(
            owner=owner,
            name=name,
            content=content,
            convention=convention,
            checksum=checksum,
        )
        db.add(b)
        db.flush()
        bid = b.id
    try:
        rows, extra = parse(content)
        with Session.begin() as db:
            b = db.get(Batch, bid)
            raws = [
                Raw(
                    batch=bid,
                    number=i,
                    source=r["source"],
                    external=r.get("record_id", ""),
                    fields=r,
                )
                for i, r in enumerate(rows, 1)
            ]
            db.add_all(raws)
            db.flush()
            b.summary = {"rows": len(rows), "extra": extra}
            from .workflow import process

            process(db, b, raws)
            b.state = "completed"
    except Exception as exc:
        with Session.begin() as db:
            b = db.get(Batch, bid)
            b.state = "failed"
            b.error = (
                str(exc)
                if isinstance(exc, ValueError)
                else "Processing failed. No changes were committed."
            )
        if not isinstance(exc, ValueError):
            raise
    return bid
