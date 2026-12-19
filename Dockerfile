# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
# Quantum Circuit Studio Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy package specifications
COPY pyproject.toml README.md ./

# Copy source code and assets
COPY quantum_studio/ ./quantum_studio/
COPY assets/ ./assets/

# Install dependencies and package
RUN pip install --no-cache-dir -e .

EXPOSE 8050

ENV STUDIO_HOST="0.0.0.0"
ENV STUDIO_PORT=8050
ENV STUDIO_DEBUG=false

CMD ["python", "-m", "quantum_studio.app", "--host", "0.0.0.0", "--port", "8050"]
