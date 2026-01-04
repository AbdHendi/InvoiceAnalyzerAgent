FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UV_SYSTEM_PYTHON=1 \
    UV_CACHE_DIR=/opt/uv-cache

# Set the working directory in the container
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    wget \
    && rm -rf /var/lib/apt/lists/*

# Create uv cache directory
RUN mkdir -p /opt/uv-cache

# Copy requirements file for dependency installation (cached layer)
COPY requirements.txt .

# Install dependencies with cache mount
RUN --mount=type=cache,target=/opt/uv-cache \
    uv pip install -r requirements.txt

# Copy the entire application code (separate layer for faster rebuilds)
COPY . .

# Expose port
EXPOSE 5000

# Run the application
CMD ["uvicorn", "main:app", "--reload", "--host", "0.0.0.0", "--port", "5000"]

