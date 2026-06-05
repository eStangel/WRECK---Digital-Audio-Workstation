FROM python:3.13-slim

# sounddevice loads PortAudio at import time; soundfile uses libsndfile.
RUN apt-get update \
    && apt-get install -y --no-install-recommends libportaudio2 libsndfile1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install dependencies first so this layer is cached unless requirements change.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Then copy the source (changes here don't bust the dependency layer above).
COPY . .

EXPOSE 8000

# Bind to 0.0.0.0 so it's reachable from outside the container; no --reload.
CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}"]