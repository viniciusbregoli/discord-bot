FROM python:3.12-slim

WORKDIR /app

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# Copy dependency files
COPY pyproject.toml uv.lock ./

# Install dependencies
RUN uv sync --frozen --no-dev

# Create non-root user
RUN useradd -m -u 1000 botuser && chown -R botuser:botuser /app

# Copy application files
COPY --chown=botuser:botuser main.py .
COPY --chown=botuser:botuser data/ data/

# Switch to non-root user
USER botuser

# Run the bot using the virtual environment directly
CMD [".venv/bin/python", "main.py"]
