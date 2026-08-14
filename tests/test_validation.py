from gridselect.models import ApplicationRequirements
from gridselect.validation import validate_requirements


def sample_requirements(**overrides) -> ApplicationRequirements:
    data = dict(
        customer_name="Commercial Facility",
        application_type="commercial facility",
        facility_type="Commercial building",
        region="Canada",
        description="Main service monitoring",
        phase="three",
        wiring="3P4W",
        nominal_voltage=600,
        frequency=60,
        service_current=1200,
        ct_primary=1500,
        ct_secondary=5,
        pt_required=False,
        circuit_count=1,
        monitoring=["Voltage", "Current", "Power", "Energy", "Power factor", "Frequency", "Demand"],
        protocols=["Modbus TCP", "Ethernet"],
        ethernet_available=True,
        rs485_available=False,
        cloud_connectivity=False,
        on_prem_only=True,
        historian_required=True,
        local_display_required=True,
        mounting="panel",
        revenue_grade_required=False,
        data_retention_days=90,
        remote_dashboard=True,
        api_access=True,
    )
    data.update(overrides)
    return ApplicationRequirements(**data)


def test_valid_commercial_application_passes() -> None:
    result = validate_requirements(sample_requirements())

    assert result.status == "VALID"
    assert result.errors == []


def test_ct_primary_below_service_current_is_invalid() -> None:
    result = validate_requirements(sample_requirements(ct_primary=800))

    assert result.status == "INCOMPATIBLE"
    assert "CT primary rating cannot be below expected service current." in result.errors


def test_bad_phase_wiring_combination_is_invalid() -> None:
    result = validate_requirements(sample_requirements(phase="single", wiring="3P4W"))

    assert result.status == "INCOMPATIBLE"
