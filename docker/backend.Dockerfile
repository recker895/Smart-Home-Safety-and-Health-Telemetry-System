FROM python:3.9-slim

WORKDIR /workspace

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    procps \
    && rm -rf /var/lib/apt/lists/*

# Copy dependencies lists
COPY backend/requirements.txt ./backend_requirements.txt
COPY ml/requirements.txt ./ml_requirements.txt

# Install python dependencies
RUN pip install --no-cache-dir -r ./backend_requirements.txt
RUN pip install --no-cache-dir -r ./ml_requirements.txt

# Copy source code files
COPY backend/app/ ./backend/app/
COPY ml/ ./ml/

EXPOSE 8000

ENV PYTHONPATH="/workspace/backend/app:/workspace/ml"

WORKDIR /workspace/backend/app
CMD ["python", "main.py"]
