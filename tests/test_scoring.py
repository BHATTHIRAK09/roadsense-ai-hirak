from backend.scoring import calculate_priority, priority_label, severity_label


def test_priority_increases_with_traffic():
    assert calculate_priority(60, 9) > calculate_priority(60, 2)


def test_priority_increases_with_damage():
    assert calculate_priority(80, 5) > calculate_priority(30, 5)


def test_priority_bounds():
    assert 0 <= calculate_priority(0, 1) <= 100
    assert calculate_priority(100, 10) == 100


def test_labels():
    assert severity_label(75) == "High"
    assert severity_label(50) == "Medium"
    assert severity_label(10) == "Low"
    assert priority_label(75) == "Urgent"
    assert priority_label(55) == "High"
    assert priority_label(30) == "Medium"
    assert priority_label(10) == "Low"
