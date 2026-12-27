import pytest
from clearcut.claims.import_csv import parse_csv
from clearcut.claims.model import Claim


def test_parse_csv_basic():
    text = "title,start,end,claimant,type\nA,00:01,00:05,LBL,audio\n"
    claims = parse_csv(text)
    assert len(claims) == 1
    assert claims[0].title == "A"
    assert claims[0].start == 1.0 and claims[0].end == 5.0


def test_parse_csv_missing_columns():
    with pytest.raises(ValueError):
        parse_csv("title,claimant\nA,B\n")


def test_claim_validation():
    with pytest.raises(ValueError):
        Claim(id="1", title="X", start=5, end=3)


def test_duration():
    c = Claim(id="1", title="X", start=2, end=5)
    assert c.duration() == 3
