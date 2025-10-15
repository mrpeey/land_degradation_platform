# Use a slim Python base image for a small footprint
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Install system dependencies if needed (ca-certificates, curl recommended)
RUN apt-get update -y && apt-get install -y --no-install-recommends \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy dependency files first for better caching
COPY requirements.txt ./

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY . .

# Expose Flask port
EXPOSE 5000

# Default environment (override as needed)
ENV FLASK_HOST=0.0.0.0 \
    FLASK_PORT=5000

# Run the API
CMD ["python", "-m", "src.terra_genesis.api"]
