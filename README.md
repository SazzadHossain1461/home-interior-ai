# Home Interior AI

Modern AI-powered web app for Bangladeshi Traditional Nokshikata style room design.

## Stack
- Frontend: Next.js, TailwindCSS, React, Three.js
- Backend: FastAPI, PostgreSQL, SQLAlchemy, Celery
- Storage: Firebase (assets/images)
- ML: PyTorch, Stable Diffusion, ControlNet

## Getting Started (Local Only — No Docker)

### Requirements
- Python 3.10+
- Node.js (v18+) and npm
- PostgreSQL (14+)

### 1. Install and Start PostgreSQL (Windows)
- Download installer: https://www.postgresql.org/download/windows/
- Set username/password to: **postgres/postgres** (or update `.env`)
- Create a database: `homeinterior`

### 2. Backend (FastAPI)
- Create a Python virtual environment:
  ```bash
  python -m venv .venv
  .venv\Scripts\activate  # Windows
  # or
  source .venv/bin/activate # Linux/macOS
  ```
- Install dependencies:
  ```bash
  pip install -r backend/requirements.txt
  ```
- Copy `.env.example` to `.env` and update secrets as needed.
- Run migrations (optionally add Alembic for real migrations).
- Start the backend:
  ```bash
  cd backend
  uvicorn app.main:app --reload
  ```
- API docs: http://localhost:8000/docs

### 3. Frontend (Next.js)
- Open another terminal.
- Install dependencies:
  ```bash
  cd frontend
  npm install
  ```
- Start dev server:
  ```bash
  npm run dev
  ```
- Frontend: http://localhost:3000

## Testing Features

### Quick Test
Run the automated test script:
```bash
python tests/backend/test_api_endpoints.py
```

Or use the shell script:
```bash
bash scripts/test_features.sh
```

### Manual Testing
1. **Start servers** (backend on :8000, frontend on :3000)
2. **Register/Login** at http://localhost:3000
3. **Upload an image** with metadata
4. **Click "Stylize"** to test AI stylization (requires ML dependencies)
5. **Test recommendations** at http://localhost:8000/api/v1/recommendations/trending

See `tests/README.md` for detailed testing instructions.

## Troubleshooting
- Ensure PostgreSQL is running and DB credentials match `.env` settings.
- If you encounter errors about missing tables, run Alembic migrations or create them manually.
- Use `python-dotenv` for local env var loading.
- **ML Stylization:** First run downloads ~4GB model files. Ensure sufficient disk space and internet.
- **Recommendations:** First load downloads Pinterest dataset from Hugging Face (may take time).

## Environment Variables
- `SD_MODEL_ID` - Stable Diffusion model ID or path (default: "runwayml/stable-diffusion-v1-5")
- See `.env.example` for database and other configs.

## Folder Structure
See project-root for an overview.
