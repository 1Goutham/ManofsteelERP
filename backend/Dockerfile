# Man of Steel ERP — API (FastAPI)
FROM python:3.13-slim
RUN pip install --no-cache-dir uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy PYTHONUNBUFFERED=1
WORKDIR /app
COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --frozen --no-dev --no-install-project
COPY . .
ENV PATH="/app/.venv/bin:$PATH"
# Apply database migrations and load the plan list, then start ONE API process
# (the daily jobs run inside it).
CMD ["sh", "-c", "alembic upgrade head && python -m app.cli sync-plans && uvicorn app.main:app --host 0.0.0.0 --port 8000 --proxy-headers"]
