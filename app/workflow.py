import csv
import io
import json
import re
from collections import Counter, defaultdict

from sqlalchemy import select

from .db import Affected, Event, Issue, Link, Property, Raw
from .rules import FIELDS, Finding, conflicts, groups, key, normalize, strong


def event(db, p, ids, actor, action, old, new, reason):
    db.add(
        Event(
            batch=p.batch,
            prop=p.id,
            sources=ids,
            actor=actor,
            action=action,
            before=old,
            after=new,
            reason=reason,
        )
    )


def finding(db, p, item, ids, state="open"):
    issue = Issue(
        prop=p.id,
        code=item.code,
        severity=item.severity,
        field=item.field,
        detail=item.detail,
        state=state,
    )
    db.add(issue)
    db.flush()
    db.add_all([Affected(issue=issue.id, raw=i) for i in ids])


def identity(row):
    return json.dumps(key(row))


def prepare(raw, b):
    row, issues = normalize(raw.fields, b.created.year, b.convention)
    if not raw.source.strip():
        issues.append(
            Finding(
                "error",
                "source",
                "missing_source",
                "Identify the source before approval.",
            )
        )
    return row, issues


def format_finding(k, original, canonical):
    # Storage scale and case-only address keys are representations, not defects.
    if not original or not canonical:
        return False
    if k == "address" and original.upper() == canonical:
        return False
    return not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", original)


def build(db, b, raws, prepared, actor="system", reason=""):
    rows = [r for r, _ in prepared]
    ids = [r.id for r in raws]
    diff = conflicts(rows)
    values = {
        k: next((r[k] for r in rows if r[k]), None) if k not in diff else None
        for k in FIELDS
    }
    lineage = {
        k: [i for i, r in zip(ids, rows) if r[k] and r[k] == v]
        for k, v in values.items()
    }
    multi = len(ids) > 1
    pending = multi and (
        not strong(rows)
        or bool(diff)
        or any(
            f.field in ("address", "state", "source")
            or f.code == "invalid_zip"
            or f.severity == "error"
            and not f.code.startswith("missing_")
            for _, fs in prepared
            for f in fs
        )
    )
    p = Property(
        batch=b.id,
        fields=values,
        lineage=lineage,
        status="ready",
        identity=identity(rows[0]),
    )
    db.add(p)
    db.flush()
    for raw, (row, issues) in zip(raws, prepared):
        db.add(Link(prop=p.id, raw=raw.id, normalized=row))
        for k, v in row.items():
            original = raw.fields.get(k)
            if original != v and actor == "system":
                event(
                    db,
                    p,
                    [raw.id],
                    "system",
                    "Normalize " + k,
                    {k: original},
                    {k: v},
                    "v1.1 · canonical " + k + " format",
                )
                if format_finding(k, original, v):
                    finding(
                        db,
                        p,
                        Finding("info", k, "format_" + k, "Canonical representation"),
                        [raw.id],
                        "auto",
                    )
        for f in issues:
            recovered = (
                not pending
                and f.code.startswith("missing_")
                and bool(values.get(f.field))
            )
            if recovered:
                event(
                    db,
                    p,
                    [raw.id] + lineage[f.field],
                    "system",
                    "Fill " + f.field,
                    {f.field: None},
                    {f.field: values[f.field]},
                    "Unanimous value from matching records",
                )
            else:
                p.status = "review"
            finding(db, p, f, [raw.id], "auto" if recovered else "open")
    if multi:
        finding(
            db,
            p,
            Finding(
                "conflict",
                "address",
                "duplicate",
                "Matching street, city and state. Verify unit, ZIP and listing identity.",
            ),
            ids,
            "open" if pending else "auto",
        )
        for k in sorted(diff):
            finding(
                db,
                p,
                Finding(
                    "conflict",
                    k,
                    "conflict_" + k,
                    "Sources disagree. Select a value or separate the records.",
                ),
                [i for i, r in zip(ids, rows) if r[k]],
            )
        if pending:
            p.status = "review"
        event(
            db,
            p,
            ids,
            "system",
            "Group for review" if pending else "Consolidate",
            {str(i): r for i, r in zip(ids, rows)},
            values,
            "Normalized location match · "
            + (
                "identity or values need review" if pending else "compatible assertions"
            ),
        )
    if not multi and actor == "system":
        event(
            db,
            p,
            ids,
            "system",
            "Validate",
            {},
            {"status": p.status},
            "v1.1 · checked required fields, types and plausibility",
        )
    if actor != "system":
        p.status = "review"
        finding(
            db,
            p,
            Finding(
                "info", "review", "awaiting_approval", "Verify the separate property."
            ),
            ids,
        )
        event(db, p, ids, actor, "Keep separate", {}, values, reason)
    return p


def process(db, b, raws):
    prepared = [prepare(r, b) for r in raws]
    for indices in groups([r for r, _ in prepared]):
        build(db, b, [raws[i] for i in indices], [prepared[i] for i in indices])
    db.flush()
    by_source = defaultdict(lambda: {"rows": 0, "affected": 0})
    for raw, (row, issues) in zip(raws, prepared):
        stats = by_source[raw.source.strip() or "Unspecified"]
        stats["rows"] += 1
        if issues or any(
            raw.fields.get(k) != v and format_finding(k, raw.fields.get(k), v)
            for k, v in row.items()
        ):
            stats["affected"] += 1
    b.summary = {
        "sources": dict(by_source),
        **b.summary,
        "initial": snapshot(db, b, True),
        "automatic": snapshot(db, b),
    }


def snapshot(db, b, initial=False):
    rows = db.execute(
        select(Issue.id, Issue.code, Issue.state, Affected.raw)
        .join(Affected, Affected.issue == Issue.id)
        .join(Property, Property.id == Issue.prop)
        .where(Property.batch == b.id, Property.status != "merged")
    )
    affected = set()
    findings = {}
    for i, code, state, raw in rows:
        if initial or state == "open":
            affected.add(raw)
            findings[i] = code
    affected.update(
        db.scalars(
            select(Link.raw)
            .join(Property, Property.id == Link.prop)
            .where(Property.batch == b.id, Property.status == "rejected")
        )
    )
    return dict(
        counts=dict(Counter(findings.values())),
        affected=len(affected),
        findings=len(findings),
    )


def links(db, p):
    return db.execute(
        select(Link, Raw)
        .join(Raw, Raw.id == Link.raw)
        .where(Link.prop == p.id, Link.active)
        .order_by(Raw.number)
    ).all()


def opened(db, p):
    return db.scalars(
        select(Issue).filter_by(prop=p.id, state="open").order_by(Issue.id)
    ).all()


def check_collision(db, p, row):
    if identity(row) == p.identity:
        return
    street, c, s = key(row)
    for other in db.scalars(
        select(Property).where(
            Property.batch == p.batch,
            Property.id != p.id,
            Property.status.not_in(["rejected", "merged"]),
        )
    ):
        a, city, state = json.loads(other.identity)
        if (
            (c, s) == (city, state)
            and street.partition(" UNIT ")[0] == a.partition(" UNIT ")[0]
            and (a == street or " UNIT " not in a or " UNIT " not in street)
        ):
            raise ValueError(
                "This change overlaps another property. Resolve the identity in a corrected import."
            )


def decide(db, b, p, action, edits, reason, actor):
    if p.status == "merged" or (p.status == "rejected" and action != "reopen"):
        raise ValueError("This decision is closed.")
    items = links(db, p)
    ids = [r.id for _, r in items]
    active = opened(db, p)
    if not reason.strip():
        raise ValueError("Give a reason for this decision.")
    old = {"status": p.status, "values": p.fields, "lineage": p.lineage}
    if action == "reopen" and p.status != "rejected":
        raise ValueError("Only rejected properties can be reopened.")
    if action == "reject":
        p.status = "rejected"
        for f in active:
            f.state = "excluded"
    elif action == "split" and len(ids) > 1:
        p.status = "merged"
        for f in active:
            f.state = "resolved"
        for link, raw in items:
            link.active = False
            build(db, b, [raw], [prepare(raw, b)], actor, reason)
    elif action == "reopen":
        p.status = "review"
        for f in db.scalars(select(Issue).filter_by(prop=p.id, state="excluded")):
            f.state = "open"
    elif action in ("save", "approve"):
        proposed = p.fields | edits
        row, issues = normalize(proposed, b.created.year, b.convention)
        if any(not r.source.strip() for _, r in items):
            row["source"] = (proposed.get("source") or "").strip()
            if not row["source"]:
                issues.append(
                    Finding(
                        "error",
                        "source",
                        "missing_source",
                        "Identify the missing source.",
                    )
                )
        for f in active:
            if f.code.startswith("conflict_") and not row.get(f.field):
                raise ValueError(
                    "Choose a value for " + f.field + " or separate the records."
                )
        check_collision(db, p, row)
        if action == "approve" and any(f.severity == "error" for f in issues):
            raise ValueError(
                "Correct before approval: "
                + ", ".join(f.code for f in issues if f.severity == "error")
            )
        for f in active:
            f.state = (
                "acknowledged"
                if action == "approve" and f.severity == "warning"
                else "resolved"
            )
        p.lineage = {
            k: [r.id for l, r in items if v and l.normalized.get(k) == v]
            or (["manual"] if v else [])
            for k, v in row.items()
        }
        p.fields = row
        p.identity = identity(row)
        p.status = "approved" if action == "approve" else "review"
        for f in issues:
            finding(db, p, f, ids, "acknowledged" if action == "approve" else "open")
    else:
        raise ValueError("Unsupported decision.")
    if (action == "save" and not issues) or (action == "reopen" and not opened(db, p)):
        finding(
            db,
            p,
            Finding(
                "info",
                "review",
                "awaiting_approval",
                "Changes saved. Confirm the edited values.",
            ),
            ids,
        )
    p.version += 1
    event(
        db,
        p,
        ids,
        actor,
        action,
        old,
        {
            "status": p.status,
            "values": p.fields,
            "lineage": p.lineage,
            "submitted": edits if action in ("save", "approve") else {},
            "acknowledged": [f.code for f in issues] if action == "approve" else [],
            "decisions": [f.code for f in active],
        },
        reason,
    )


def eligible(b, p, blocking, source_rows):
    if (
        b.state != "completed"
        or p.status not in ("ready", "approved")
        or blocking
        or not source_rows
    ):
        return False
    row, issues = normalize(p.fields, b.created.year, b.convention)
    return (
        all(p.fields.get(k) == v for k, v in row.items())
        and all(r.source.strip() or p.fields.get("source") for r in source_rows)
        and all(f.severity == "warning" and p.status == "approved" for f in issues)
    )


def inventory(db, b):
    props = db.scalars(
        select(Property)
        .where(Property.batch == b.id, Property.status != "merged")
        .order_by(Property.id)
    ).all()
    sources = defaultdict(list)
    problems = defaultdict(list)
    for pid, r in db.execute(
        select(Link.prop, Raw)
        .join(Raw, Raw.id == Link.raw)
        .where(Raw.batch == b.id, Link.active)
        .order_by(Raw.number)
    ):
        sources[pid].append(r)
    for f in db.scalars(
        select(Issue)
        .join(Property, Property.id == Issue.prop)
        .where(Property.batch == b.id, Issue.state == "open")
    ):
        problems[f.prop].append(f)
    return [
        (
            p,
            sources[p.id],
            problems[p.id],
            eligible(b, p, problems[p.id], sources[p.id]),
        )
        for p in props
    ]


def safe(value):
    s = str(value) if value is not None else ""
    return "'" + s if s.lstrip().startswith(("=", "+", "-", "@")) else s


def export(rows):
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(
        ["property_id", *FIELDS, "source", "source_rows", "record_ids", "review_status"]
    )
    for p, raws, _, ok in rows:
        if ok:
            writer.writerow(
                map(
                    safe,
                    [
                        p.id,
                        *[p.fields.get(k) for k in FIELDS],
                        " | ".join(
                            dict.fromkeys(
                                r.source.strip() or p.fields.get("source", "")
                                for r in raws
                            )
                        ),
                        "|".join(str(r.number) for r in raws),
                        "|".join(r.external for r in raws),
                        p.status,
                    ],
                )
            )
    return output.getvalue()
