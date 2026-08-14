# Architecture

GridSelect AI is a working application-engineering configurator for fictional energy-metering products.

```mermaid
flowchart LR
    Wizard[Customer Requirements Wizard] --> Validation[Engineering Validation]
    Validation --> Catalog[Fictional Product Catalog]
    Catalog --> Filters[Hard Compatibility Filters]
    Filters --> Scoring[Recommendation Scoring]
    Scoring --> BOM[BOM Generator]
    Scoring --> Explanation[AI/Rule Explanation Layer]
    BOM --> Report[Customer-Facing Report]
    Explanation --> Report
    Report --> Dashboard[FastAPI Dashboard]
    Dashboard --> Store[SQLite Application Store]
```

The deterministic engine makes all compatibility decisions. The explanation layer describes those decisions and cannot override validation errors, protocol blockers, voltage limits, CT compatibility, logging requirements, or power-quality requirements.

## Runtime Components

- FastAPI application and JSON API
- Jinja2 application engineering dashboard
- YAML fictional product catalog
- validation and sizing modules
- deterministic recommendation engine
- SQLite application history
- downloadable HTML solution report

## Data Flow

Customer requirements are collected through a form, converted into an `ApplicationRequirements` object, validated, matched against the catalog, scored, and stored with the recommendation result. Reports are generated from the stored result so the output remains tied to the original calculation.
