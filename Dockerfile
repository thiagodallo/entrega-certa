# CAMADA: Infraestrutura
# RESPONSABILIDADE: imagem da API. Instala as dependências travadas no uv.lock,
#                   roda sem root e sobe o uvicorn na porta 8000.
# SITUAÇÃO: implementada.
FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim

WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PYTHONUNBUFFERED=1 \
    PATH="/app/.venv/bin:$PATH"

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

COPY api ./api
COPY db ./db
COPY web ./web

RUN useradd --system --no-create-home api
USER api

EXPOSE 8000
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
