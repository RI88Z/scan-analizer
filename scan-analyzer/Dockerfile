FROM python:3.13.9-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy poetry files
COPY pyproject.toml poetry.lock* ./

# Install poetry
RUN pip install poetry

# Configure poetry: don't create virtual env, install dependencies
RUN poetry config virtualenvs.create false && \
    poetry install --no-root --no-ansi --no-interaction

# Copy application code
COPY src/ ./src/

# Expose port
EXPOSE 8000

# Run the application using poetry run
CMD ["poetry", "run", "uvicorn", "src.scan_analyzer.main:app", "--host", "0.0.0.0", "--port", "8000"]