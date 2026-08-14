from __future__ import annotations

import json
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, Response
from fastapi.templating import Jinja2Templates

from gridselect.catalog import catalog_disclaimer, load_catalog
from gridselect.models import ApplicationRequirements
from gridselect.recommender import recommend
from gridselect.report import render_solution_report
from gridselect.store import initialize_store, list_applications, load_result, result_to_dict, save_result


BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_store()
    yield


app = FastAPI(title="GridSelect AI", version="1.0.0", lifespan=lifespan)


def dashboard_context() -> dict:
    applications = list_applications(10)
    return {
        "applications": applications,
        "catalog": load_catalog(),
        "disclaimer": catalog_disclaimer(),
        "metrics": {
            "applications_this_week": len(applications),
            "awaiting_clarification": sum(1 for item in applications if item["status"] == "NEEDS CLARIFICATION"),
            "configured": sum(1 for item in applications if item["recommended_product"]),
            "catalog_products": len(load_catalog()),
        },
    }


@app.get("/", response_class=HTMLResponse)
def dashboard(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(request, "dashboard.html", dashboard_context())


@app.get("/applications", response_class=HTMLResponse)
def applications(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(request, "applications.html", {"applications": list_applications(100)})


@app.post("/applications", response_class=HTMLResponse)
async def create_application(request: Request) -> HTMLResponse:
    form = await request.form()
    data: dict = {}
    for key in form.keys():
        values = form.getlist(key)
        data[key] = values if len(values) > 1 else values[0]
    requirements = ApplicationRequirements.from_form(data)
    result = recommend(requirements)
    application_id = save_result(result)
    return templates.TemplateResponse(
        request,
        "result.html",
        {"application_id": application_id, "result": json.loads(json.dumps(result_to_dict(result))), "disclaimer": catalog_disclaimer()},
    )


@app.get("/applications/{application_id}", response_class=HTMLResponse)
def application_detail(application_id: int, request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request,
        "result.html",
        {"application_id": application_id, "result": load_result(application_id), "disclaimer": catalog_disclaimer()},
    )


@app.get("/catalog", response_class=HTMLResponse)
def catalog(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(request, "catalog.html", {"catalog": load_catalog(), "disclaimer": catalog_disclaimer()})


@app.get("/compare", response_class=HTMLResponse)
def compare(request: Request, products: str | None = None) -> HTMLResponse:
    catalog_items = load_catalog()
    selected_ids = (products.split(",") if products else ["gridmeter-300", "gridmeter-pq", "branchmonitor-24"])[:3]
    selected = [item for item in catalog_items if item.id in selected_ids]
    return templates.TemplateResponse(
        request,
        "compare.html",
        {"catalog": catalog_items, "selected": selected, "selected_ids": selected_ids},
    )


@app.get("/reports/{application_id}.html")
def report(application_id: int) -> Response:
    result = load_result(application_id)
    html = render_report_from_dict(result)
    return Response(
        html,
        media_type="text/html",
        headers={"Content-Disposition": f"attachment; filename=gridselect_report_{application_id}.html"},
    )


@app.get("/api/catalog")
def api_catalog() -> list[dict]:
    return [item.__dict__ for item in load_catalog()]


@app.get("/api/applications")
def api_applications() -> list[dict]:
    return list_applications(100)


@app.get("/api/applications/{application_id}")
def api_application(application_id: int) -> dict:
    return load_result(application_id)


def render_report_from_dict(result: dict) -> str:
    from html import escape

    req = result["requirements"]
    recommended = result.get("recommended")
    rows = "\n".join(
        f"<tr><td>{item['qty']}</td><td>{escape(item['item'])}</td><td>{escape(item['category'])}</td><td>{escape(item['notes'])}</td></tr>"
        for item in result["bom"]
    )
    product_name = recommended["name"] if recommended else "No compatible product"
    clarifications = result["validation"].get("clarifications", [])
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>GridSelect AI Report</title>
<style>body{{font-family:Arial,sans-serif;margin:32px;color:#242821}}table{{border-collapse:collapse;width:100%}}td,th{{border:1px solid #ccd2c5;padding:8px;text-align:left}}h1,h2{{color:#173b30}}</style></head>
<body><h1>GridSelect AI Solution Report</h1>
<p><strong>Customer/Application:</strong> {escape(req['customer_name'])}</p>
<p><strong>Disclaimer:</strong> Fictional sample catalog for application-engineering demonstration.</p>
<h2>Customer Requirements</h2><p>{escape(req['facility_type'])} / {escape(req['application_type'])} / {escape(req['region'])}</p><p>{escape(req['description'])}</p>
<h2>Electrical System</h2><p>{req['nominal_voltage']} V, {req['phase']}-phase, {req['wiring']}, {req['frequency']} Hz, {req['service_current']} A service.</p>
<h2>Recommended Configuration</h2><p><strong>{escape(product_name)}</strong></p><p>{escape(result['customer_summary'])}</p>
<h2>Technical Rationale</h2><p>{escape(result['explanation'])}</p>
<h2>CT Recommendation</h2><p>{escape(result['ct_recommendation']['ratio'])}, quantity {result['ct_recommendation']['quantity']}.</p>
<h2>Bill of Materials</h2><table><thead><tr><th>Qty</th><th>Item</th><th>Category</th><th>Notes</th></tr></thead><tbody>{rows}</tbody></table>
<h2>Clarifications Required</h2><ul>{''.join(f'<li>{escape(item)}</li>' for item in clarifications) or '<li>No clarifications recorded.</li>'}</ul>
<h2>Implementation Notes</h2><ul>{''.join(f'<li>{escape(item)}</li>' for item in result['implementation_notes'])}</ul>
</body></html>"""
