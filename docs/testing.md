# Testing

The automated tests cover:

- engineering validation
- invalid phase and wiring combinations
- CT sizing
- protocol compatibility filtering
- deterministic recommendation selection
- power-quality product selection
- BOM generation
- report generation
- FastAPI dashboard and catalog API
- SQLite persistence

Run:

```powershell
pytest -q
python -m compileall src web
```
