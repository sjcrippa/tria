# TRIA - Development Commands

# Backend
dev:
	cd backend && uv run uvicorn app.main:app --reload --port 8000

test:
	cd backend && uv run pytest tests/ -v

# Frontend
ui:
	cd frontend && bun dev

build:
	cd frontend && bun run build
