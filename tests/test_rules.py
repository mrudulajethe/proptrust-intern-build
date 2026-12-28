import pytest

from app.rules import conflicts, groups, normalize, strong

BASE = dict(
    address="51 River Rd",
    city="Boston",
    state="MA",
    zip="02110",
    list_price="252000",
    property_type="Duplex",
    beds="3",
    baths="1.5",
    sqft="1450",
    status="New",
    listed_date="2025-05-01",
    source="A",
)


def clean(**kw):
    return normalize(BASE | kw, 2026)


def test_safe():
    assert not clean()[1]
    r, issues = clean(
        address=" 51 river ROAD ",
        list_price="$252,000.00",
        sqft="1,450 sqft",
        city=" Ft Worth ",
    )
    assert not issues and normalize(r, 2026) == (r, [])
    assert (
        r["zip"] == "02110"
        and r["city"] == "Fort Worth"
        and r["address"] == "51 RIVER RD"
    )


@pytest.mark.parametrize(
    "k,value,level",
    [
        ("zip", "", "warning"),
        ("zip", "6414", "error"),
        ("list_price", "12abc", "error"),
        ("beds", "1.2", "error"),
        ("list_price", "-1", "error"),
        ("list_price", "12", "warning"),
        ("sqft", "45000", "warning"),
        ("listed_date", "02-04-2026", "error"),
        ("listed_date", "2025-02-29", "error"),
    ],
)
def test_issues(k, value, level):
    row, issues = clean(**{k: value})
    assert len(issues) == 1 and issues[0].severity == level
    if value == "12":
        assert row[k] == "12.00"


def test_matching():
    rows = [
        clean(address="51 River " + s)[0] for s in ("Rd Apt 1", "Road Unit 1", "Rd #2")
    ]
    assert list(groups(rows)) == [[0, 1], [2]] and strong(rows[:2])
    assert not conflicts(rows[:2])
    assert not strong(rows + [clean()[0]])
    assert not strong([clean(zip=z)[0] for z in ("02110", "", "02111")])
    assert conflicts([clean()[0], clean(list_price="12")[0]]) == {"list_price"}


def test_dates():
    assert clean(listed_date="17-11-2026")[0]["listed_date"] == "2026-11-17"
    assert (
        normalize(BASE | dict(listed_date="01/02/2025"), 2026, True)[0]["listed_date"]
        == "2025-01-02"
    )


def test_unit_and_direction():
    for a, b in [
        ("51 N River Rd", "51 S River Rd"),
        ("51A River Rd", "51 River Rd"),
        ("51 Aptitude Lane", "51 Unit itude Lane"),
    ]:
        assert len(list(groups([clean(address=a)[0], clean(address=b)[0]]))) == 2
