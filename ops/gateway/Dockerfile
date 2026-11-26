FROM cdke-vllm:0.32.0-torchao0.18.0

WORKDIR /app
COPY --chown=10001:10001 cdke /app/cdke
ENV PYTHONPATH=/app HOME=/tmp HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
USER 10001:10001
EXPOSE 8080
ENTRYPOINT ["python3", "-m", "cdke.inference.server"]
