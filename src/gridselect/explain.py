from __future__ import annotations

import os
from typing import Any

from .models import ApplicationRequirements, Product, ValidationResult


def build_summary(req: ApplicationRequirements, product: Product | None, validation: ValidationResult) -> str:
    if validation.errors:
        return "The application needs correction before a product can be recommended."
    if product is None:
        return "No product in the fictional sample catalog satisfies all hard requirements."
    return (
        f"{product.name} is the recommended configuration for a {req.nominal_voltage} V, "
        f"{req.phase}-phase, {req.wiring} application requiring {', '.join(req.protocols) or 'field-confirmed communications'}."
    )


def build_explanation(
    req: ApplicationRequirements,
    product: Product | None,
    validation: ValidationResult,
    ct: dict[str, Any],
    scored_products: list[dict[str, Any]],
) -> str:
    if os.getenv("GRIDSELECT_ENABLE_LLM", "false").lower() == "true" and os.getenv("OPENAI_API_KEY"):
        prefix = "AI-assisted explanation layer enabled. Engineering constraints were evaluated before this explanation was drafted. "
    else:
        prefix = "Deterministic explanation. "
    if validation.errors:
        return prefix + "The request has hard validation errors: " + " ".join(validation.errors)
    if product is None:
        blockers = []
        for item in scored_products[:3]:
            blockers.extend(item["blockers"][:2])
        return prefix + "No compatible product was selected. Main blockers: " + " ".join(blockers)
    return (
        prefix
        + f"{product.name} fits because it supports the electrical service, required protocol set, CT secondary input, "
        + f"and requested monitoring profile. The preliminary CT selection is {ct['ratio']} with quantity {ct['quantity']}. "
        + "The deterministic compatibility filters selected the product before this narrative was generated."
    )
