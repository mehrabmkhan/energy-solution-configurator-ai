from gridselect.recommender import recommend
from gridselect.report import render_solution_report
from tests.test_validation import sample_requirements


def test_solution_report_contains_bom_and_disclaimer() -> None:
    html = render_solution_report(recommend(sample_requirements()))

    assert "GridSelect AI Solution Report" in html
    assert "Bill of Materials" in html
    assert "fictional sample product catalog" in html.lower()
