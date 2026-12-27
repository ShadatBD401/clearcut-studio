from clearcut.claims.model import Claim
from clearcut.ui.main_window import _complement


def test_complement_no_claims():
    assert _complement([], 10.0) == [(0.0, 10.0)]


def test_complement_middle():
    claims = [Claim(id="1", title="a", start=3, end=5)]
    assert _complement(claims, 10.0) == [(0.0, 3.0), (5.0, 10.0)]


def test_complement_overlapping():
    claims = [
        Claim(id="1", title="a", start=2, end=5),
        Claim(id="2", title="b", start=4, end=7),
    ]
    assert _complement(claims, 10.0) == [(0.0, 2.0), (7.0, 10.0)]


def test_complement_full_cover():
    claims = [Claim(id="1", title="a", start=0, end=10)]
    assert _complement(claims, 10.0) == []
