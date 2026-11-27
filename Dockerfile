FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1
ENV CMAKE_ARGS="-DGGML_NATIVE=OFF"
WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl ca-certificates build-essential cmake \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

ARG MODEL_URL=https://huggingface.co/kaninielmolahen/LIGHT-AI-3B/resolve/main/LIGHT-AI-3B-Q4_K_M.gguf
RUN curl -L --retry 3 -o /app/model.gguf "$MODEL_URL" \
    && ls -la /app/model.gguf \
    && python3 -c "import struct; d=open('/app/model.gguf','rb').read(8); assert d[:4]==b'GGUF', 'not a gguf file: %r' % d[:60]"

COPY app ./app

EXPOSE 8000
CMD uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}
