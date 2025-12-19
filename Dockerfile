# Dockerfile for running the FastAPI example application
# Note: This is optional - the library itself doesn't require Docker

FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements-api.txt requirements.txt
RUN pip install --no-cache-dir -r requirements-api.txt

# Copy application code
COPY . .

# Install the library in editable mode
RUN pip install -e .

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Run the FastAPI application
CMD ["uvicorn", "fieldsense.api.app:app", "--host", "0.0.0.0", "--port", "8000"]
