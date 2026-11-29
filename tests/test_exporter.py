from core.exporter import safe_stem


def test_safe_stem_removes_windows_invalid_characters():
    assert safe_stem('a:b/c?.pdf') == "a_b_c_"
