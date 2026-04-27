FROM python:3.14-slim

RUN apt-get update && apt-get install -y --no-install-recommends git \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY pyproject.toml .
RUN pip install --no-cache-dir ".[dev]" || pip install --no-cache-dir .

COPY src/ src/
COPY examples/ examples/

EXPOSE 8000

CMD ["agent-council", "serve", "--config", "examples/quant-research/config.yaml", "--host", "0.0.0.0"]
