from gridselect.recommender import recommend
from gridselect.sizing import recommend_ct
from tests.test_validation import sample_requirements


def test_recommends_gridmeter_300_for_600v_modbus_tcp_application() -> None:
    result = recommend(sample_requirements())

    assert result.recommended is not None
    assert result.recommended.name == "GridMeter 300"
    assert result.validation.status == "VALID"
    assert result.bom[0]["item"] == "GridMeter 300"


def test_power_quality_requirement_selects_pq_meter() -> None:
    result = recommend(
        sample_requirements(
            application_type="power quality application",
            monitoring=["Voltage", "Current", "Power", "Energy", "Power factor", "Frequency", "Demand", "Power quality"],
            revenue_grade_required=True,
            protocols=["Modbus TCP", "MQTT"],
        )
    )

    assert result.recommended is not None
    assert result.recommended.name == "GridMeter PQ"


def test_protocol_filter_blocks_rs485_only_products_for_modbus_tcp() -> None:
    result = recommend(sample_requirements(protocols=["Modbus TCP"]))
    scored = {item["product"].name: item for item in result.scored_products}

    assert scored["GridMeter 100"]["compatible"] is False
    assert "Missing required protocol(s): Modbus TCP." in scored["GridMeter 100"]["blockers"]


def test_ct_sizing_selects_next_standard_rating() -> None:
    ct = recommend_ct(sample_requirements(service_current=1200, ct_primary=1200))

    assert ct["primary_rating"] == 1500
    assert ct["quantity"] == 3
