# syntax=docker/dockerfile:1
FROM langflowai/langflow:latest

RUN mkdir -p /app/flows /app/langflow-config-dir /app/components
WORKDIR /app

COPY flows /app/flows
COPY components /app/components
COPY langflow-config-dir /app/langflow-config-dir
COPY docker.env /app/.env
ENV PYTHONPATH=/app \
    LANGFLOW_LOAD_FLOWS_PATH=/app/flows \
    LANGFLOW_CONFIG_DIR=/app/langflow-config-dir \
    LANGFLOW_COMPONENTS_PATH=/app/components \
    LANGFLOW_LOG_ENV=container

EXPOSE 7860

CMD ["langflow", "run", "--env-file", "/app/.env", "--host", "0.0.0.0", "--port", "7860"]
