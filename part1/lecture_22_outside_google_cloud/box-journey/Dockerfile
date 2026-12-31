FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir uv==0.10.0 && adduser --disabled-password --gecos "" runner
COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --locked --no-dev --no-cache
COPY agents agents
COPY common common
COPY server server
COPY scripts scripts
COPY places places
USER runner
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1
CMD ["sh", "-c", "exec uvicorn server.app:app --host 0.0.0.0 --port ${PORT:-8080}"]
