"""Pure rules. Canonical fields are JSON-compatible strings or null."""

import re
from collections import defaultdict
from datetime import date
from decimal import Decimal
from typing import NamedTuple

from .ingest import COLUMNS

FIELDS = [k for k in COLUMNS if k not in ("id", "record_id", "source")]
MONEY = {"list_price", "arv_estimate", "repair_estimate", "rent_estimate_monthly"}
NUMBERS = MONEY | set("sqft beds baths year_built lot_sqft days_listed".split())
HARD = set("address city state list_price sqft property_type".split())
OPTIONAL = set("beds baths zip listed_date status".split())
BOUNDS = {
    "list_price": (10000, 2000000),
    "sqft": (300, 10000),
    "beds": (0, 15),
    "baths": (0, 15),
}
STATES = set(
    "AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY".split()
)
CITIES = {
    s.lower(): s
    for s in [
        "Dallas",
        "Houston",
        "Fort Worth",
        "Kansas City",
        "Memphis",
        "Indianapolis",
        "Atlanta",
    ]
}
CITIES.update({"ft worth": "Fort Worth", "kansas cty": "Kansas City"})
SUFFIX = dict(
    zip(
        "STREET AVENUE BOULEVARD LANE DRIVE COURT ROAD PLACE WAY TERRACE".split(),
        "ST AVE BLVD LN DR CT RD PL WAY TER".split(),
    )
)
ZIP = r"[0-9]{5}(?:-[0-9]{4})?"


class Finding(NamedTuple):
    severity: str
    field: str
    code: str
    detail: str


def address(value):
    s = " ".join(value.upper().split())
    # Accept a compact terminal unit marker without stripping the unit itself.
    s = re.sub(r"(?<=\S)#(?=[A-Z0-9-]+$)", " #", s)
    s = re.sub(
        r"\s+(?:(?:APT\.?|APARTMENT|UNIT)\s+|#)\s*#?\s*([A-Z0-9-]+)$", r" UNIT \1", s
    )
    street, sep, unit = s.partition(" UNIT ")
    parts = street.split()
    if len(parts) >= 3 and parts[-1].count(".") <= 1:
        end = parts[-1].rstrip(".")
        if end in SUFFIX or end in SUFFIX.values():
            parts[-1] = SUFFIX.get(end, end)
    return " ".join(parts) + sep + unit


def iso(value, confirmed):
    if re.fullmatch(r"[0-9]{4}([-/])[0-9]{2}\1[0-9]{2}", value):
        return date.fromisoformat(value.replace("/", "-")).isoformat()
    if not re.fullmatch(r"[0-9]{1,2}([-/])[0-9]{1,2}\1[0-9]{4}", value):
        raise ValueError
    a, b, y = map(int, re.split("[-/]", value))
    m, d = (a, b) if "/" in value else (b, a)
    parsed = date(y, m, d)
    if m != d and d <= 12 and not confirmed:
        return None
    return parsed.isoformat()


def number(field, v):
    if len(v) > 60:
        raise ValueError
    if field == "sqft":
        v = re.sub(r"\s*sqft$", "", v, flags=re.I)
    if field in MONEY:
        v = v.removeprefix("$")
    if not re.fullmatch(r"-?(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)(?:\.[0-9]{1,2})?", v):
        raise ValueError
    n = Decimal(v.replace(",", ""))
    if (
        n >= 10**18
        or n < 0
        or (n == 0 and field in ("list_price", "sqft", "year_built", "lot_sqft"))
    ):
        raise ValueError
    if field in MONEY:
        return f"{abs(n) if n==0 else n:.2f}"
    if field == "baths":
        return format(n, "f").rstrip("0").rstrip(".") if "." in v else str(n)
    if n != int(n):
        raise ValueError
    return str(int(n))


def normalize(row, year, confirmed=False):
    out, issues = {}, []
    for k in FIELDS:
        v = " ".join((row.get(k) or "").split())
        if not v:
            out[k] = None
            if k in HARD | OPTIONAL:
                issues.append(
                    Finding(
                        "error" if k in HARD else "warning",
                        k,
                        "missing_" + k,
                        "No value supplied.",
                    )
                )
            continue
        try:
            if k == "address":
                v = address(v)
                street = v.partition(" UNIT ")[0]
                if not any(c.isalpha() for c in street) or re.fullmatch(
                    r"[0-9]+[A-Z]?", street
                ):
                    raise ValueError
                if not re.fullmatch(r"[0-9]+[A-Z]? [^ ]+.*", v) or re.search(
                    r"\b(?:SUITE|STE|FLOOR|BLDG|APT|UNIT$)\b|#", v
                ):
                    issues.append(
                        Finding(
                            "warning",
                            k,
                            "unclear_address",
                            "Confirm the house number and unit.",
                        )
                    )
            elif k == "city":
                if not any(c.isalpha() for c in v):
                    raise ValueError
                v = CITIES.get(v.lower(), v)
            elif k == "state":
                v = v.upper()
                if v not in STATES:
                    raise ValueError
            elif k == "zip" and not re.fullmatch(ZIP, v):
                raise ValueError
            elif k == "listed_date":
                parsed = iso(v, confirmed)
                if not parsed:
                    issues.append(
                        Finding(
                            "error",
                            k,
                            "ambiguous_date",
                            "Specify the intended date in YYYY-MM-DD.",
                        )
                    )
                else:
                    v = parsed
            elif k in NUMBERS:
                v = number(k, v)
                limits = {**BOUNDS, "year_built": (1800, year + 1)}.get(k)
                if limits and not limits[0] <= Decimal(v) <= limits[1]:
                    issues.append(
                        Finding(
                            "warning",
                            k,
                            "unusual_" + k,
                            f"Outside expected range {limits[0]:,} to {limits[1]:,}. Confirm or correct.",
                        )
                    )
            elif k in ("property_type", "status"):
                choices = (
                    ["Single Family", "Duplex", "Townhouse"]
                    if k == "property_type"
                    else ["Active", "New", "Pending"]
                )
                v = next((s for s in choices if s.lower() == v.lower()), v)
                if v not in choices:
                    issues.append(
                        Finding(
                            "warning",
                            k,
                            "unknown_" + k,
                            "Unfamiliar category. Confirm or correct.",
                        )
                    )
        except ValueError:
            issues.append(
                Finding(
                    "error",
                    k,
                    "invalid_" + k,
                    "Invalid value. Correct the format or domain before approval.",
                )
            )
        out[k] = v
    return out, issues


def key(row):
    return tuple((row.get(k) or "").upper() for k in ("address", "city", "state"))


def groups(rows):
    """Block by street. An unspecified unit alongside known units needs human review."""
    blocks = defaultdict(list)
    for i, r in enumerate(rows):
        street, city, state = key(r)
        if not all((street, city, state)):
            yield [i]
        else:
            blocks[street.partition(" UNIT ")[0], city, state].append(i)
    for (street, _, _), ids in blocks.items():
        units = defaultdict(list)
        for i in ids:
            units[rows[i]["address"]].append(i)
        if street in units:
            yield ids
        else:
            yield from units.values()


def conflicts(rows):
    # Use the same comparison semantics as the match key.
    return {k for k in FIELDS if len({comparison(k, r[k]) for r in rows if r[k]}) > 1}


def comparison(field, value):
    return value.upper() if field == "city" and value else value


def strong(rows):
    zips = {r["zip"][:5] for r in rows if r["zip"] and re.fullmatch(ZIP, r["zip"])}
    return (
        len(zips) == 1
        and len({key(r) for r in rows}) == 1
        and all(all(key(r)) for r in rows)
    )
