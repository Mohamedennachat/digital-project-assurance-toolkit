from src.rag import need_rag, overall_rag


def test_no_findings_is_green():
    assert need_rag([]) == "Green"


def test_low_only_is_green():
    assert need_rag(["Low"]) == "Green"


def test_medium_only_is_amber():
    assert need_rag(["Medium", "Low"]) == "Amber"


def test_any_high_is_red_even_with_medium():
    assert need_rag(["Medium", "High"]) == "Red"


def test_overall_is_worst_need():
    assert overall_rag(["Green", "Red", "Amber"]) == "Red"


def test_overall_is_amber_when_no_red():
    assert overall_rag(["Green", "Amber"]) == "Amber"


def test_overall_is_green_when_no_needs():
    assert overall_rag([]) == "Green"