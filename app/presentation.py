"""Labels and display formatting for the server-rendered views."""

from decimal import Decimal, InvalidOperation

from .rules import MONEY

LABELS = {
    "address": "Street address",
    "beds": "Bedrooms",
    "baths": "Bathrooms",
    "sqft": "Floor area (sq ft)",
    "lot_sqft": "Lot area (sq ft)",
    "zip": "ZIP code",
    "listed_date": "Listing date",
    "arv_estimate": "Estimated value after repairs",
    "rent_estimate_monthly": "Estimated monthly rent",
    "duplicate": "Possible duplicate",
    "awaiting_approval": "Awaiting approval",
    "ambiguous_date": "Ambiguous date",
    "unclear_address": "Unclear address",
    "conflict_list_price": "Conflicting prices",
    "conflict_listed_date": "Conflicting listing dates",
    "format_sqft": "Floor area formatting",
    "format_list_price": "Price formatting",
    "format_listed_date": "Date formatting",
    "format_city": "City spelling or case",
    "format_address": "Address formatting",
    "format_status": "Status formatting",
    "format_state": "State formatting",
}
PREFIX = {
    "conflict": "Conflicting",
    "missing": "Missing",
    "invalid": "Invalid",
    "unusual": "Unusual",
    "unknown": "Unrecognized",
    "format": "Standardized",
}


def label(key):
    if key in LABELS:
        return LABELS[key]
    prefix, _, field = key.partition("_")
    if prefix in PREFIX and field:
        name = label(field)
        return PREFIX[prefix] + " " + (name if name.startswith("ZIP") else name.lower())
    return key.replace("_", " ").capitalize()


def display(value, field):
    if not value:
        return "—"
    if field in MONEY:
        try:
            n = Decimal(value)
            if n.is_finite() and n >= 0 and n < 10**18 and format(n, ".2f") == value:
                return f"${n:,.2f}" if n % 1 else f"${n:,.0f}"
        except InvalidOperation:
            pass
    return value


def choices(items, fields):
    result = {}
    for k in fields:
        options = {}
        for link, raw in items:
            value = link.normalized.get(k)
            if value:
                options.setdefault(value, []).append(
                    raw.source.strip() or f"Row {raw.number}"
                )
        result[k] = options
    return result


def guidance(finding):
    """Give the reviewer a usable format without suggesting a replacement value."""
    if not finding.code.startswith("invalid_"):
        return finding.detail
    field = finding.field
    hints = {
        "list_price": "Enter a positive USD amount with up to two decimal places.",
        "listed_date": "Enter a real calendar date in YYYY-MM-DD format.",
        "zip": "Use five digits or ZIP+4. Clear the field if the ZIP is unknown.",
        "state": "Use a two-letter US state code or DC.",
        "city": "Enter a city name containing a letter.",
        "address": "Include a street name and preserve the unit number.",
        "sqft": "Enter the floor area as a positive whole number of square feet.",
        "beds": "Enter a whole number of bedrooms, zero or greater.",
        "baths": "Enter a nonnegative bathroom count. Fractions such as 1.5 are allowed.",
        "year_built": "Enter a positive whole year.",
        "lot_sqft": "Enter a positive whole number of square feet.",
        "days_listed": "Enter a whole number of days, zero or greater.",
    }
    if field in MONEY and field != "list_price":
        return "Enter a nonnegative USD estimate with up to two decimal places."
    return hints.get(field, finding.detail)
