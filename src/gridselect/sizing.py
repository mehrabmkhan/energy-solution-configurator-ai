from __future__ import annotations

from .models import ApplicationRequirements


STANDARD_CT_PRIMARY = [50, 100, 200, 400, 600, 800, 1000, 1200, 1500, 2000, 2500, 3000, 4000]


def recommend_ct(req: ApplicationRequirements) -> dict:
    minimum = max(req.service_current, req.ct_primary)
    target = minimum * 1.15
    selected = next((rating for rating in STANDARD_CT_PRIMARY if rating >= target), STANDARD_CT_PRIMARY[-1])
    phase_count = 1 if req.phase == "single" else 3
    quantity = phase_count * max(1, req.circuit_count if req.application_type.lower() == "branch circuit monitoring" else 1)
    return {
        "primary_rating": selected,
        "secondary_rating": req.ct_secondary,
        "ratio": f"{selected}:{req.ct_secondary:g} A",
        "quantity": quantity,
        "basis": "Selected at or above 115% of expected service current and requested CT primary.",
    }
