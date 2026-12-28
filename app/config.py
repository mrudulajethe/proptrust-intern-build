"""Read deployment secrets only at runtime. Production never loads a local dotenv file."""

import os
from ipaddress import ip_address

from dotenv import load_dotenv
from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError

if os.getenv("APP_ENV") != "production":
    load_dotenv()

PRODUCTION = os.getenv("APP_ENV", "development") == "production"
SYNTHETIC_ONLY = (
    os.getenv("SYNTHETIC_ONLY", "true" if PRODUCTION else "false") == "true"
)
SECURE_COOKIE = PRODUCTION or os.getenv("SECURE_COOKIE") == "true"


def postgres_url(value, production):
    if not value:
        raise RuntimeError("Set DATABASE_URL to a PostgreSQL connection string.")
    try:
        url = make_url(value)
        if url.drivername not in ("postgres", "postgresql", "postgresql+psycopg"):
            raise ValueError
        if production:
            host = (url.host or "").lower().rstrip(".")
            try:
                addr = ip_address(host)
            except ValueError:
                addr = None
            if (
                not host
                or host.startswith("/")
                or host == "localhost"
                or (addr and (addr.is_loopback or addr.is_unspecified))
                or not url.database
                or not url.username
                or not url.password
                or {"host", "hostaddr", "service"} & url.query.keys()
            ):
                raise ValueError
    except (ValueError, TypeError, ArgumentError):
        # Avoid database URLs in startup diagnostics, including SQLAlchemy parser errors.
        raise RuntimeError(
            "Invalid DATABASE_URL. Use the private managed PostgreSQL URL in production."
        ) from None
    return url.set(drivername="postgresql+psycopg")
