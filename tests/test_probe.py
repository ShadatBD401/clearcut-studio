from clearcut.media.probe import _parse_fps, probe


def test_parse_fps_valid():
    assert _parse_fps("30000/1001") is not None
    assert abs(_parse_fps("24/1") - 24.0) < 1e-6


def test_parse_fps_invalid():
    assert _parse_fps("0/0") is None
    assert _parse_fps(None) is None
    assert _parse_fps("garbage") is None


def test_probe_tiny_video(tiny_video):
    info = probe(tiny_video)
    assert info.has_video and info.has_audio
    assert 2.5 < info.duration < 3.5
    assert info.width == 320 and info.height == 240
