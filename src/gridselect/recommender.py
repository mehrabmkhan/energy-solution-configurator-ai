from __future__ import annotations

from .catalog import load_catalog
from .explain import build_explanation, build_summary
from .models import ApplicationRequirements, Product, RecommendationResult
from .sizing import recommend_ct
from .validation import validate_requirements


def _compatibility(product: Product, req: ApplicationRequirements) -> tuple[bool, list[str], list[str]]:
    blockers: list[str] = []
    matches: list[str] = []

    if req.phase not in product.phases:
        blockers.append(f"Does not support {req.phase}-phase service.")
    else:
        matches.append(f"Supports {req.phase}-phase service.")
    if req.wiring not in product.wiring:
        blockers.append(f"Does not support {req.wiring} wiring.")
    if not product.voltage_min <= req.nominal_voltage <= product.voltage_max:
        blockers.append(f"Voltage range {product.voltage_min}-{product.voltage_max} V does not cover {req.nominal_voltage} V.")
    else:
        matches.append("Voltage range is compatible.")
    if req.service_current > product.service_current_max:
        blockers.append(f"Service current exceeds {product.service_current_max} A product limit.")
    if req.ct_secondary not in product.ct_secondary:
        blockers.append(f"Does not support {req.ct_secondary:g} A CT secondary.")
    missing_protocols = [protocol for protocol in req.protocols if protocol not in product.protocols]
    if missing_protocols:
        blockers.append("Missing required protocol(s): " + ", ".join(missing_protocols) + ".")
    else:
        matches.append("Required protocols are supported.")
    if req.historian_required and not product.logging:
        blockers.append("Historical logging is required but not supported.")
    if "Power quality" in req.monitoring and not product.power_quality:
        blockers.append("Power quality monitoring is required but not supported.")
    if req.local_display_required and not product.display:
        blockers.append("Local display is required but not available.")
    if req.revenue_grade_required and not product.revenue_grade:
        blockers.append("Revenue-grade capability is required but not available.")
    return not blockers, blockers, matches


def _score(product: Product, req: ApplicationRequirements, compatible: bool, matches: list[str]) -> int:
    if not compatible:
        return 0
    score = product.base_score + len(matches) * 3
    score += sum(4 for item in req.monitoring if item in product.measurements)
    if req.ethernet_available and product.ethernet:
        score += 8
    if req.remote_dashboard and "Modbus TCP" in product.protocols:
        score += 5
    if req.api_access and ("Modbus TCP" in product.protocols or "MQTT" in product.protocols):
        score += 5
    if req.historian_required:
        score += min(product.memory_days, req.data_retention_days) // 15
    if req.mounting == product.mounting:
        score += 4
    if req.application_type.lower() in product.application_fit:
        score += 8
    if req.circuit_count > 6 and product.id == "branchmonitor-24":
        score += 15
    return min(score, 100)


def generate_bom(req: ApplicationRequirements, product: Product | None, ct: dict) -> list[dict]:
    if product is None:
        return []
    bom = [{"qty": 1, "item": product.name, "category": "Energy meter", "notes": product.category}]
    bom.append({"qty": ct["quantity"], "item": f"Split-core CT {ct['ratio']}", "category": "Current transformers", "notes": ct["basis"]})
    if "Modbus TCP" in req.protocols or req.ethernet_available:
        bom.append({"qty": 1, "item": "Ethernet communication connection", "category": "Communications", "notes": "Use existing Ethernet where available."})
    if "RS-485" in req.protocols or "Modbus RTU" in req.protocols:
        bom.append({"qty": 1, "item": "RS-485 communication wiring", "category": "Communications", "notes": "Confirm termination and biasing in field design."})
    if product.mounting == "din rail":
        bom.append({"qty": 1, "item": "DIN rail mounting kit", "category": "Mounting", "notes": "Panel space to be confirmed."})
    else:
        bom.append({"qty": 1, "item": "Panel mounting hardware", "category": "Mounting", "notes": "Confirm cutout and enclosure details."})
    if req.pt_required:
        bom.append({"qty": 3 if req.phase == "three" else 1, "item": "Potential transformer set", "category": "Voltage inputs", "notes": "Ratio and burden require engineering confirmation."})
    return bom


def recommend(req: ApplicationRequirements, catalog: list[Product] | None = None) -> RecommendationResult:
    products = catalog or load_catalog()
    validation = validate_requirements(req)
    ct = recommend_ct(req)
    scored: list[dict] = []
    for product in products:
        compatible, blockers, matches = _compatibility(product, req)
        score = _score(product, req, compatible, matches)
        scored.append({"product": product, "compatible": compatible, "score": score, "blockers": blockers, "matches": matches})
    scored.sort(key=lambda item: item["score"], reverse=True)
    compatible_products = [item["product"] for item in scored if item["compatible"]]
    recommended = compatible_products[0] if compatible_products and not validation.errors else None
    alternatives = compatible_products[1:3] if recommended else []
    bom = generate_bom(req, recommended, ct)
    explanation = build_explanation(req, recommended, validation, ct, scored)
    summary = build_summary(req, recommended, validation)
    notes = [
        "Confirm panel space, CT window size, and safe installation method before procurement.",
        "Confirm final communication topology and IP/RS-485 addressing during design review.",
        "This sample catalog is fictional and should not be used as a manufacturer submittal.",
    ]
    return RecommendationResult(req, validation, recommended, alternatives, scored, ct, bom, explanation, summary, notes)
