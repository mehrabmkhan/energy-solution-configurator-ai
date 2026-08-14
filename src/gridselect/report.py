from __future__ import annotations

from html import escape

from .models import RecommendationResult


def render_solution_report(result: RecommendationResult) -> str:
    req = result.requirements
    product = result.recommended
    rows = "\n".join(
        f"<tr><td>{item['qty']}</td><td>{escape(item['item'])}</td><td>{escape(item['category'])}</td><td>{escape(item['notes'])}</td></tr>"
        for item in result.bom
    )
    alternatives = "".join(f"<li>{escape(item.name)}</li>" for item in result.alternatives) or "<li>No compatible alternate selected.</li>"
    product_name = product.name if product else "No compatible product"
    return f"""<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>GridSelect AI Solution Report</title>
<style>body{{font-family:Arial,sans-serif;margin:32px;color:#20231f}} table{{border-collapse:collapse;width:100%}}td,th{{border:1px solid #ccd2c5;padding:8px;text-align:left}} h1,h2{{color:#173b30}}</style></head>
<body>
<h1>GridSelect AI Solution Report</h1>
<p><strong>Customer/Application:</strong> {escape(req.customer_name)}</p>
<p><strong>Disclaimer:</strong> This report uses a fictional sample product catalog for application-engineering demonstration.</p>
<h2>Customer Requirements</h2>
<p>{escape(req.facility_type)} / {escape(req.application_type)} / {escape(req.region)}</p>
<p>{escape(req.description)}</p>
<h2>Electrical System</h2>
<p>{req.nominal_voltage} V, {req.phase}-phase, {req.wiring}, {req.frequency} Hz, {req.service_current} A service.</p>
<h2>Recommended Configuration</h2>
<p><strong>{escape(product_name)}</strong></p>
<p>{escape(result.customer_summary)}</p>
<h2>Technical Rationale</h2>
<p>{escape(result.explanation)}</p>
<h2>CT Recommendation</h2>
<p>{escape(result.ct_recommendation['ratio'])}, quantity {result.ct_recommendation['quantity']}.</p>
<h2>Bill of Materials</h2>
<table><thead><tr><th>Qty</th><th>Item</th><th>Category</th><th>Notes</th></tr></thead><tbody>{rows}</tbody></table>
<h2>Alternatives</h2>
<ul>{alternatives}</ul>
<h2>Clarifications Required</h2>
<ul>{''.join(f'<li>{escape(item)}</li>' for item in result.validation.clarifications) or '<li>No clarifications recorded.</li>'}</ul>
<h2>Implementation Notes</h2>
<ul>{''.join(f'<li>{escape(item)}</li>' for item in result.implementation_notes)}</ul>
</body></html>"""
