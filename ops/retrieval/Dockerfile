FROM cdke-gateway:0.1.0

USER root
RUN pip install --no-cache-dir 'psycopg[binary]==3.3.3'
COPY --chown=10001:10001 cdke /app/cdke
USER 10001:10001
ENTRYPOINT ["python3"]
