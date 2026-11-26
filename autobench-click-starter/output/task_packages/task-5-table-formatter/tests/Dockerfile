FROM python:3.11-slim

RUN apt-get update && apt-get install -y --no-install-recommends git patch && rm -rf /var/lib/apt/lists/*

WORKDIR /app

RUN pip install --no-cache-dir flit_core==3.11.0 pytest==8.4.1

COPY . /tests/
