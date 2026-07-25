import pytest

from scopeguard.tools.diff import argument_distance, diff_arguments


def test_type_aware_argument_distance():
    assert argument_distance(True, False) == 1.0
    assert argument_distance("private", "public") > 0
    assert argument_distance(["a", "b"], ["b", "c"]) == pytest.approx(2 / 3)
    assert argument_distance(10, 15, numeric_range=10) == 0.5


def test_argument_diff_reports_only_changed_values():
    result = diff_arguments(
        {"visibility": "public", "name": "demo"},
        {"visibility": "private", "name": "demo"},
    )
    assert [item["argument_name"] for item in result] == ["visibility"]
