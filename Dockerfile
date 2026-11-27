FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1
WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends curl ca-certificates musl && rm -rf /var/lib/apt/lists/* \
    && ln -sf /usr/lib/x86_64-linux-musl/libc.so.6 /usr/lib/x86_64-linux-gnu/libc.musl-x86_64.so.1 && ldconfig

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu

ARG MODEL_URL=https://huggingface.co/kaninielmolahen/LIGHT-AI-3B/resolve/main/LIGHT-AI-3B-Q4_K_M.gguf
RUN curl -L --retry 3 -o /app/model.gguf "$MODEL_URL"

COPY app ./app

EXPOSE 8000
CMD uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}
