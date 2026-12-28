import hashlib
import os
import secrets
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal
from urllib.parse import urlencode

from fastapi import FastAPI, Form, HTTPException, Request, Response, UploadFile
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field, ValidationError
from sqlalchemy import select, text
from starlette.concurrency import run_in_threadpool

from .db import Batch, Event, Property, Session, init_db
from .ingest import LIMIT, ingest
from .rules import FIELDS
from .workflow import (
    current_issues,
    decide,
    export,
    inventory,
    links,
    opened,
    snapshot,
    split_reason,
)


@asynccontextmanager
async def lifespan(app):
    init_db()
    yield


app = FastAPI(lifespan=lifespan)


@app.get("/health")
def health():
    with Session() as db:
        db.execute(text("SELECT 1 FROM imports LIMIT 1"))
    return {"status": "ok"}


root = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=root / "templates")


@app.middleware("http")
async def workspace(request: Request, call_next):
    token = request.cookies.get("pt") or secrets.token_hex(32)
    request.state.owner = hashlib.sha256(token.encode()).hexdigest()
    if request.method == "POST":
        if request.headers.get("sec-fetch-site") == "cross-site":
            return Response(status_code=403)
        if "content-length" not in request.headers:
            return Response("Content-Length required", status_code=411)
        if int(request.headers.get("content-length", "0")) > LIMIT + 65536:
            return Response("Upload too large", status_code=413)
    response = await call_next(request)
    if not request.cookies.get("pt"):
        response.set_cookie(
            "pt",
            token,
            httponly=True,
            samesite="strict",
            secure=os.getenv("SECURE_COOKIE") == "true",
            max_age=2592000,
        )
    response.headers["Cache-Control"] = "no-store"
    return response


@app.get("/")
def home(request: Request, error: str = ""):
    with Session() as db:
        batches = db.scalars(
            select(Batch).filter_by(owner=request.state.owner).order_by(Batch.id.desc())
        ).all()
        return templates.TemplateResponse(
            request, "home.html", dict(batches=batches, error=error, limit=LIMIT)
        )


@app.post("/import")
def upload(
    request: Request,
    file: UploadFile | None = None,
    sample: bool = Form(False),
    convention: bool = Form(False),
    repeat: bool = Form(False),
):
    try:
        if sample:
            name = "messy-properties.csv"
            data = (root.parent / "data" / name).read_bytes()
        elif file:
            name = Path(file.filename or "upload.csv").name
            data = file.file.read(LIMIT + 1)
        else:
            raise ValueError("Choose a CSV file first.")
        bid = ingest(request.state.owner, name, data, convention, repeat)
        with Session() as db:
            result = db.get(Batch, bid)
            return RedirectResponse(
                "/b/" + str(bid) if result.state == "completed" else "/", 303
            )
    except ValueError as exc:
        return RedirectResponse("/?" + urlencode({"error": str(exc)}), 303)


app.mount("/static", StaticFiles(directory=root / "static"), name="static")
templates.env.filters["label"] = (
    lambda s: s.replace("_", " ")
    .capitalize()
    .replace("zip", "ZIP")
    .replace("Zip", "ZIP")
    .replace("Sqft", "Sq ft")
)


def batch_for(db, request, bid, lock=False):
    q = select(Batch).filter_by(owner=request.state.owner, id=bid, state="completed")
    b = db.scalar(q.with_for_update() if lock else q)
    if not b:
        raise HTTPException(404, "Import unavailable in this workspace.")
    return b


def property_for(db, b, pid):
    p = db.scalar(select(Property).filter_by(id=pid, batch=b.id))
    if not p or p.status == "merged":
        raise HTTPException(404, "Record no longer active.")
    return p


@app.get("/b/{bid}")
def overview(
    request: Request,
    bid: int,
    tab: Literal["overview", "review", "clean", "rejected"] = "overview",
    q: str = "",
    issue: str = "",
    notice: str = "",
):
    with Session() as db:
        b = batch_for(db, request, bid)
        data = inventory(db, b)
        ready = sum(x[-1] for x in data)
        rejected = sum(p.status == "rejected" for p, *_ in data)
        review = len(data) - ready - rejected
        current = snapshot(db, b, current=data)
        before, after = b.summary["initial"], b.summary["automatic"]
        codes = sorted(
            set(before["counts"]) | set(current["counts"]) | set(after["counts"])
        )
        filters = sorted(
            {f.code for p, _, fs, _ in data if p.status != "rejected" for f in fs}
        )
        results = []
        for p, rs, fs, ok in data:
            if tab != (
                "clean" if ok else "rejected" if p.status == "rejected" else "review"
            ):
                continue
            if issue and not any(f.code == issue for f in fs):
                continue
            if (
                q.casefold()
                not in " ".join(
                    str(v)
                    for d in [p.fields] + [r.fields for r in rs]
                    for v in d.values()
                ).casefold()
            ):
                continue
            results.append((p, rs, fs))
        return templates.TemplateResponse(
            request,
            "overview.html",
            dict(
                b=b,
                tab=tab,
                q=q,
                issue=issue,
                ready=ready,
                review=review,
                rejected=rejected,
                total=len(data),
                before=before,
                after=after,
                current=current,
                codes=codes,
                filters=filters,
                results=results,
                notice=notice,
            ),
        )


@app.get("/b/{bid}/export")
def download(request: Request, bid: int):
    with Session.begin() as db:
        b = batch_for(db, request, bid, True)
        return Response(
            export(inventory(db, b)),
            media_type="text/csv",
            headers={
                "Content-Disposition": f'attachment; filename="proptrust-{bid}.csv"'
            },
        )


@app.get("/b/{bid}/p/{pid}")
def detail(request: Request, bid: int, pid: int, error: str = ""):
    with Session() as db:
        b = batch_for(db, request, bid)
        p = property_for(db, b, pid)
        items = links(db, p)
        events = db.scalars(
            select(Event)
            .where(
                Event.batch == bid,
                (Event.prop == pid) | Event.sources.contains([items[0][1].id]),
            )
            .order_by(Event.id.desc())
        ).all()
        raws = [r for _, r in items]
        latest = next(
            (e.after for e in events if e.action == "approve" and e.prop == pid), {}
        )
        issues = current_issues(b, p, opened(db, p), raws, latest)
        fields = FIELDS + (
            ["source"] if any(not r.source.strip() for _, r in items) else []
        )
        alternatives = {
            k: list(
                dict.fromkeys(
                    l.normalized.get(k) for l, r in items if l.normalized.get(k)
                )
            )
            for k in fields
        }
        tab = (
            "rejected"
            if p.status == "rejected"
            else "review" if issues or p.status == "review" else "clean"
        )
        return templates.TemplateResponse(
            request,
            "detail.html",
            dict(
                b=b,
                p=p,
                items=items,
                split_required=split_reason(raws),
                events=events,
                issues=issues,
                fields=fields,
                alternatives=alternatives,
                tab=tab,
                error=error,
                flagged={f.field for f in issues},
            ),
        )


class Decision(BaseModel):
    version: int
    action: Literal["save", "approve", "reject", "split", "reopen"]
    reason: str = Field(min_length=1, max_length=500)


@app.post("/b/{bid}/p/{pid}")
async def submit(request: Request, bid: int, pid: int):
    form = await request.form()
    return await run_in_threadpool(apply, request, bid, pid, dict(form))


def apply(request, bid, pid, form):
    path = f"/b/{bid}/p/{pid}"
    try:
        d = Decision.model_validate(form)
        edits = {k: form[k] for k in FIELDS + ["source"] if k in form}
        if "\x00" in d.reason or any(
            not isinstance(v, str) or len(v) > 2000 or "\0" in v for v in edits.values()
        ):
            raise ValueError("Invalid field length or characters.")
        with Session.begin() as db:
            b = batch_for(db, request, bid, True)
            p = property_for(db, b, pid)
            if p.version != d.version:
                raise ValueError(
                    "This record changed. Review the current values before resubmitting."
                )
            decide(db, b, p, d.action, edits, d.reason, "reviewer-" + b.owner[:10])
        if d.action == "save":
            return RedirectResponse(path, 303)
        return RedirectResponse(
            f"/b/{bid}?tab=review&notice="
            + {
                "approve": "Approved",
                "split": "Separated",
                "reject": "Rejected",
                "reopen": "Reopened",
            }[d.action],
            303,
        )
    except ValueError as exc:
        msg = (
            "Check the action and give a reason."
            if isinstance(exc, ValidationError)
            else str(exc)
        )
        return RedirectResponse(path + "?" + urlencode({"error": msg}), 303)
