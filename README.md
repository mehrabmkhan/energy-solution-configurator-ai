# GridSelect AI

Energy metering application sizing and solution configurator.

GridSelect AI is a working application-engineering tool that converts customer requirements into a structured recommendation for a fictional energy-metering product catalog. It validates electrical inputs, checks protocol compatibility, sizes CTs, ranks compatible products, generates a preliminary BOM, compares products, and produces a downloadable customer-facing HTML solution report.

The product catalog is fictional and used to demonstrate application-engineering methodology. This is not affiliated with or an official product selector for any meter manufacturer.

## Live Demo

Live demo: <https://energy-solution-configurator-ai.onrender.com>

## Screenshots

Current screenshots are captured from the running application and stored in `screenshots/`.

![GridSelect AI dashboard](screenshots/dashboard.png)

![Generated recommendation](screenshots/recommendation.png)

![Product comparison](screenshots/compare.png)

## Business Problem

Application specialists often need to translate a customer's electrical system, monitoring goals, communication constraints, and operational preferences into a practical metering configuration. The work is partly technical validation and partly clear explanation.

GridSelect AI demonstrates that workflow with a deterministic rules engine and a report a customer or sales engineer could review.

## Application Engineering Workflow

1. Capture customer, facility, electrical, monitoring, communications, and operational requirements.
2. Validate engineering inputs.
3. Filter products using hard compatibility rules.
4. Score compatible products.
5. Generate CT recommendation and preliminary BOM.
6. Draft technical rationale and implementation notes.
7. Export a customer-facing report.

## System Architecture

```mermaid
flowchart LR
    Wizard[Requirements Wizard] --> Validation[Engineering Validation]
    Validation --> Catalog[Fictional Catalog]
    Catalog --> Filters[Compatibility Filters]
    Filters --> Ranking[Recommendation Ranking]
    Ranking --> BOM[BOM Generator]
    Ranking --> Report[Solution Report]
    Report --> Dashboard[FastAPI Dashboard]
```

See [docs/architecture.md](docs/architecture.md).

## Recommendation Engine

The engine uses hard filters before scoring. A product cannot be recommended if it fails voltage range, phase, wiring, current, CT secondary, protocol, logging, power-quality, display, or revenue-grade requirements.

The optional explanation layer does not override these constraints. If no LLM API key is configured, the system uses deterministic templated explanations.

## Fictional Product Catalog

The sample catalog includes:

- GridMeter 100
- GridMeter 300
- GridMeter PQ
- PanelMeter X
- BranchMonitor 24

The source of truth is `data/product_catalog.yaml`.

## Local Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install -e .
uvicorn web.main:app --host 0.0.0.0 --port 8000
```

Open `http://127.0.0.1:8000`.

## Docker

```powershell
docker compose up --build
```

## Testing

```powershell
pytest -q
python -m compileall src web
```

## API

- `GET /api/catalog`
- `GET /api/applications`
- `GET /api/applications/{application_id}`

Interactive API docs are available at `/docs`.

## Current Limitations

- Catalog data is fictional.
- Pricing is intentionally excluded.
- The downloadable report is HTML, not PDF.
- SQLite is used for demo persistence.
- Authentication is not implemented for the portfolio demo.

## Future Roadmap

- Manufacturer-approved catalog import
- PDF report export
- quote/version tracking
- user authentication
- managed database deployment
- optional LLM-generated customer language behind strict engineering constraints
