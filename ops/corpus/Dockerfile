FROM python:3.12-slim-bookworm

RUN pip install --no-cache-dir 'psycopg[binary]==3.3.3'
WORKDIR /app
COPY --chown=10001:10001 cdke /app/cdke
ENV PYTHONPATH=/app HOME=/tmp
USER 10001:10001
