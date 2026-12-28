"""Exercise one synthetic workspace. Keep this process open for the restart check."""

import csv
import io
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

import httpx

REASON = "Synthetic smoke test: assigned three bedrooms to verify persistence."


def run(url, restart):
    parts = urlsplit(url)
    if (
        (parts.scheme != "https" and parts.hostname not in ("localhost", "127.0.0.1"))
        or parts.username
        or parts.password
    ):
        raise ValueError(
            "Use an HTTPS demo URL without credentials or a local loopback URL"
        )
    with httpx.Client(base_url=url, follow_redirects=True, timeout=120) as client:

        def get(path, **kwargs):
            return client.get(path, **kwargs).raise_for_status()

        assert get("/health").json() == {"status": "ok"}
        assert "Import properties" in get("/").text
        print("Health and import screen OK")
        data = (
            Path(__file__).resolve().parents[1] / "data" / "messy-properties.csv"
        ).read_bytes()
        result = client.post(
            "/import", files={"file": ("messy-properties.csv", data, "text/csv")}
        ).raise_for_status()
        batch = result.url.path
        assert re.fullmatch(r"/b/\d+", batch)

        def cards(html):
            return [int(x) for x in re.findall(r"<strong>(\d+)</strong>", html)]

        assert cards(result.text) == [187, 182, 88, 32]
        assert (
            "30 duplicate groups" in result.text
            and "188 of 400 findings" in result.text
        )
        print(
            batch,
            "187 rows, 182 affected, 30 groups, 188 of 400 findings resolved, 88 pending, 32 ready",
        )

        def records():
            return list(csv.DictReader(io.StringIO(get(batch + "/export").text)))

        initial = records()
        assert len(initial) == 32 and not any(
            "R0047" in r["record_ids"] for r in initial
        )
        queue = get(batch, params={"tab": "review", "q": "R0047"}).text
        path = re.search(r'href="(/b/\d+/p/\d+)"', queue)[1]
        detail = get(path).text
        assert "Missing bedrooms" in detail and "R0047" in detail
        version = re.search(r'name="version" value="(\d+)"', detail)[1]
        result = client.post(
            path, data=dict(version=version, action="approve", beds="3", reason=REASON)
        ).raise_for_status()
        assert "Approved" in result.text

        def verify():
            assert REASON in get(path).text
            assert cards(get(batch).text) == [187, 182, 87, 33]
            rows = records()
            assert len(rows) == 33
            assert [
                (r["beds"], r["review_status"])
                for r in rows
                if r["record_ids"] == "R0047"
            ] == [("3", "approved")]
            print(
                "R0047 audit retained, 87 pending, 33 CSV rows including corrected property"
            )
            return rows

        before = verify()
        restart()
        assert get("/health").json() == {"status": "ok"}
        after = verify()
        assert before == after
        print(
            "Recheck OK: CSV unchanged. Confirm the restart independently in service logs."
        )


if __name__ == "__main__":
    if len(sys.argv) != 2 or not __debug__:
        raise SystemExit("Run python scripts/smoke.py https://YOUR-HOST without -O")
    run(
        sys.argv[1],
        lambda: input(
            "Restart the service. After a fresh startup and healthy status, press Enter: "
        ),
    )
