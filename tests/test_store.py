from gridselect.recommender import recommend
from gridselect.store import list_applications, save_result
from tests.test_validation import sample_requirements


def test_application_result_persists(monkeypatch, tmp_path) -> None:
    monkeypatch.setenv("GRIDSELECT_DB", str(tmp_path / "gridselect.db"))

    application_id = save_result(recommend(sample_requirements()))
    rows = list_applications()

    assert application_id == 1
    assert rows[0]["recommended_product"] == "GridMeter 300"
