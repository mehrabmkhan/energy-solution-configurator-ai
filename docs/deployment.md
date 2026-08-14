# Deployment

## Local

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

## Render

The repository includes `render.yaml` for a free Docker web service. SQLite is used for demo persistence in the container filesystem. A production version should use a managed database and authentication.
