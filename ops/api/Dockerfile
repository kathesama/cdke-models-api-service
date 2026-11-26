FROM cdke-retrieval:0.1.0

WORKDIR /app
COPY --chown=10001:10001 src/cdke /app/cdke
COPY --chown=10001:10001 models/manifest.yaml models/embedding-manifest.yaml /app/models/
COPY --chown=10001:10001 evaluation/datasets/catalog.json /app/evaluation/catalog.json
COPY --chown=10001:10001 evaluation/sufficiency-policy.json /app/evaluation/sufficiency-policy.json
COPY --chown=10001:10001 prompts/answer-v1.txt /app/prompts/answer-v1.txt
ENV PYTHONPATH=/app HOME=/tmp HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
USER 10001:10001
EXPOSE 8081
ENTRYPOINT ["python3", "-m", "cdke.api.server"]
