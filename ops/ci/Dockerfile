FROM python@sha256:34386ef0cb081344d7ec1c103ba398e6e9f64e9ab3a1509accc92a4e24a07258

ARG PROFILE
WORKDIR /app
COPY ops/ci/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt
COPY src/cdke /app/cdke
COPY scripts/ci/smoke.py /app/smoke.py
ENV PYTHONPATH=/app HOME=/tmp
RUN python /app/smoke.py "${PROFILE}"
USER 10001:10001
ENTRYPOINT ["python", "/app/smoke.py"]
