FROM python@sha256:34386ef0cb081344d7ec1c103ba398e6e9f64e9ab3a1509accc92a4e24a07258

ARG CDKE_PACKAGE_REVISION
LABEL org.opencontainers.image.version=${CDKE_PACKAGE_REVISION}

WORKDIR /app
COPY requirements.txt /app/requirements.txt
RUN python -m pip install --no-cache-dir -r /app/requirements.txt

COPY src/cdke/__init__.py /app/src/cdke/__init__.py
COPY src/cdke/inference/*.py /app/src/cdke/inference/
COPY models/manifest.yaml /app/models/manifest.yaml

ENV PYTHONPATH=/app/src PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
USER 10001:10001
CMD ["python", "-m", "cdke.inference.server"]
