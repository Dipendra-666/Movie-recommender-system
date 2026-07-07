# ─────────────────────────────────────────────────────────────
# Movie Recommender System — Production Dockerfile
# ─────────────────────────────────────────────────────────────

FROM python:3.11-slim

# ── System dependencies ─────────────────────────────────────
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        build-essential \
        curl \
        git \
        git-lfs && \
    rm -rf /var/lib/apt/lists/*

# ── Set working directory ───────────────────────────────────
WORKDIR /app

# ── Install Python dependencies first (cache-friendly) ──────
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ── Copy application code ───────────────────────────────────
COPY app.py .
COPY auth.py .
COPY database.py .
COPY recommender.py .
COPY sentiment_utils.py .
COPY custom_stemmer.py .
COPY analytics.py .
COPY ai_assistant.py .
COPY admin.py .
COPY migrate_db.py .
COPY test_app.py .
COPY style.css .

# ── Copy model files and dataset ────────────────────────────
COPY model_files/ ./model_files/
COPY Dataset/ ./Dataset/

# ── Generate Streamlit secrets from environment variable ────
# At runtime, TMDB_API_KEY env var will be injected via K8s Secret.
# This script creates .streamlit/secrets.toml on container start.
RUN mkdir -p .streamlit

# ── Streamlit configuration (disable telemetry, set port) ───
RUN echo '[server]\n\
headless = true\n\
port = 8501\n\
address = "0.0.0.0"\n\
enableCORS = false\n\
enableXsrfProtection = false\n\
\n\
[browser]\n\
gatherUsageStats = false' > .streamlit/config.toml

# ── Entrypoint script that wires env vars → secrets.toml ────
RUN echo '#!/bin/bash\n\
mkdir -p /app/.streamlit\n\
echo "[tmdb]" > /app/.streamlit/secrets.toml\n\
echo "api_key = \"${TMDB_API_KEY}\"" >> /app/.streamlit/secrets.toml\n\
exec streamlit run app.py' > /app/entrypoint.sh && \
    chmod +x /app/entrypoint.sh

# ── Expose Streamlit port ───────────────────────────────────
EXPOSE 8501

# ── Health check ────────────────────────────────────────────
HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
    CMD curl -f http://localhost:8501/_stcore/health || exit 1

# ── Run ─────────────────────────────────────────────────────
ENTRYPOINT ["/app/entrypoint.sh"]
