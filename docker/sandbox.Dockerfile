FROM python:3.10-slim

# System deps for native extension builds (numpy, pandas)
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

# Pre-bake the quant stack so sandbox starts fast
RUN pip install --no-cache-dir \
    backtrader \
    yfinance \
    pandas \
    numpy \
    matplotlib

WORKDIR /app

# Container stays idle; the orchestrator exec_run's into it
CMD ["python3", "-c", "import time; time.sleep(999999)"]
