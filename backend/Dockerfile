# backend/Dockerfile

# ---- Stage 1: Builder ----
FROM python:3.10-slim AS builder

WORKDIR /app

# Install system dependencies required for building C extensions (tree-sitter, etc.)
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    git \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Create a virtual environment so we can easily copy installed packages to the final image
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Install CPU-specific PyTorch FIRST to guarantee no NVIDIA wheels are pulled in
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu

# Install remaining dependencies from requirements.txt
RUN pip install --no-cache-dir -r requirements.txt


# ---- Stage 2: Runtime ----
FROM python:3.10-slim

WORKDIR /app

# Install git since the backend still needs it at runtime for GitPython analysis
RUN apt-get update && apt-get install -y git && rm -rf /var/lib/apt/lists/*

# Copy the pre-built virtual environment from the builder stage
COPY --from=builder /opt/venv /opt/venv

# Ensure Python uses the virtual environment
ENV PATH="/opt/venv/bin:$PATH"

# Copy the rest of the backend application code
COPY . .

# Expose the API port
EXPOSE 8000

# Command to run the application using gunicorn with uvicorn workers
CMD ["gunicorn", "main:app", "--workers", "4", "--worker-class", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:8000"]
