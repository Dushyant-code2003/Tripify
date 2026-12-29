FROM python:3.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000

WORKDIR /app

# Install system dependencies needed by native Python packages
RUN apt-get update && \
    apt-get install -y --no-install-recommends ca-certificates curl libpq-dev gcc && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy backend application source
COPY agents/ agents/
COPY api/ api/
COPY config/ config/
COPY models/ models/
COPY repository/ repository/
COPY router/ router/
COPY services/ services/
COPY tools/ tools/
COPY utils/ utils/
COPY main.py travel_planning_team.py ./

EXPOSE 8000

CMD ["sh", "-c", "uvicorn api.app:app --host 0.0.0.0 --port ${PORT:-8000}"]
