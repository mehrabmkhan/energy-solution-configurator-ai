from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Product:
    id: str
    name: str
    family: str
    category: str
    voltage_min: int
    voltage_max: int
    phases: list[str]
    wiring: list[str]
    service_current_max: int
    ct_secondary: list[float]
    protocols: list[str]
    measurements: list[str]
    logging: bool
    power_quality: bool
    ethernet: bool
    display: bool
    mounting: str
    revenue_grade: bool
    memory_days: int
    application_fit: list[str]
    base_score: int


@dataclass
class ApplicationRequirements:
    customer_name: str
    application_type: str
    facility_type: str
    region: str
    description: str
    phase: str
    wiring: str
    nominal_voltage: int
    frequency: int
    service_current: int
    ct_primary: int
    ct_secondary: float
    pt_required: bool
    circuit_count: int
    monitoring: list[str]
    protocols: list[str]
    ethernet_available: bool
    rs485_available: bool
    cloud_connectivity: bool
    on_prem_only: bool
    historian_required: bool
    local_display_required: bool
    mounting: str
    revenue_grade_required: bool
    data_retention_days: int
    remote_dashboard: bool
    api_access: bool

    @classmethod
    def from_form(cls, form: dict[str, Any]) -> "ApplicationRequirements":
        def checked(name: str) -> bool:
            return str(form.get(name, "")).lower() in {"on", "true", "1", "yes"}

        def multi(name: str) -> list[str]:
            value = form.get(name, [])
            if isinstance(value, list):
                return [str(item) for item in value if str(item)]
            if value:
                return [str(value)]
            return []

        return cls(
            customer_name=str(form.get("customer_name", "")).strip(),
            application_type=str(form.get("application_type", "")).strip(),
            facility_type=str(form.get("facility_type", "")).strip(),
            region=str(form.get("region", "")).strip(),
            description=str(form.get("description", "")).strip(),
            phase=str(form.get("phase", "three")),
            wiring=str(form.get("wiring", "3P4W")),
            nominal_voltage=int(float(form.get("nominal_voltage", 600) or 600)),
            frequency=int(float(form.get("frequency", 60) or 60)),
            service_current=int(float(form.get("service_current", 1200) or 1200)),
            ct_primary=int(float(form.get("ct_primary", 1500) or 1500)),
            ct_secondary=float(form.get("ct_secondary", 5) or 5),
            pt_required=checked("pt_required"),
            circuit_count=max(1, int(float(form.get("circuit_count", 1) or 1))),
            monitoring=multi("monitoring"),
            protocols=multi("protocols"),
            ethernet_available=checked("ethernet_available"),
            rs485_available=checked("rs485_available"),
            cloud_connectivity=checked("cloud_connectivity"),
            on_prem_only=checked("on_prem_only"),
            historian_required=checked("historian_required"),
            local_display_required=checked("local_display_required"),
            mounting=str(form.get("mounting", "panel")),
            revenue_grade_required=checked("revenue_grade_required"),
            data_retention_days=int(float(form.get("data_retention_days", 30) or 30)),
            remote_dashboard=checked("remote_dashboard"),
            api_access=checked("api_access"),
        )


@dataclass
class ValidationResult:
    status: str
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    clarifications: list[str] = field(default_factory=list)


@dataclass
class RecommendationResult:
    requirements: ApplicationRequirements
    validation: ValidationResult
    recommended: Product | None
    alternatives: list[Product]
    scored_products: list[dict[str, Any]]
    ct_recommendation: dict[str, Any]
    bom: list[dict[str, Any]]
    explanation: str
    customer_summary: str
    implementation_notes: list[str]
