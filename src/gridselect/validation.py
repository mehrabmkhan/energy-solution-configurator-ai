from __future__ import annotations

from .models import ApplicationRequirements, ValidationResult


VALID_WIRING_BY_PHASE = {
    "single": {"1P2W"},
    "three": {"3P3W", "3P4W"},
}


def validate_requirements(req: ApplicationRequirements) -> ValidationResult:
    errors: list[str] = []
    warnings: list[str] = []
    clarifications: list[str] = []

    if not req.customer_name:
        errors.append("Customer or application name is required.")
    if req.phase not in VALID_WIRING_BY_PHASE:
        errors.append("Phase must be single or three.")
    elif req.wiring not in VALID_WIRING_BY_PHASE[req.phase]:
        errors.append(f"{req.wiring} is not compatible with {req.phase}-phase service.")
    if req.nominal_voltage <= 0:
        errors.append("Nominal voltage must be positive.")
    if req.frequency not in {50, 60}:
        warnings.append("Confirm frequency. The sample catalog is intended for 50 Hz or 60 Hz systems.")
    if req.service_current <= 0:
        errors.append("Service current must be positive.")
    if req.ct_primary < req.service_current:
        errors.append("CT primary rating cannot be below expected service current.")
    if req.ct_secondary not in {0.333, 1, 5}:
        warnings.append("CT secondary value is uncommon for this sample catalog.")
    if not req.protocols:
        clarifications.append("Confirm required communication protocol before issuing a final recommendation.")
    if req.historian_required and req.data_retention_days <= 0:
        errors.append("Data retention must be positive when historical logging is required.")
    if req.remote_dashboard and not (req.ethernet_available or req.cloud_connectivity):
        clarifications.append("Remote dashboard requested; confirm network path or cloud connectivity.")
    if "Power quality" in req.monitoring and req.phase != "three":
        clarifications.append("Power quality applications are usually evaluated on three-phase services; confirm scope.")
    if req.nominal_voltage > 600 and not req.pt_required:
        warnings.append("Services above 600 V often require PT review; confirm metering voltage input method.")
    if req.circuit_count > 1 and req.application_type.lower() not in {"branch circuit monitoring", "tenant metering"}:
        clarifications.append("Multiple circuits requested; confirm whether one meter per circuit or branch monitoring is preferred.")

    status = "INCOMPATIBLE" if errors else "NEEDS CLARIFICATION" if clarifications or warnings else "VALID"
    return ValidationResult(status=status, errors=errors, warnings=warnings, clarifications=clarifications)
