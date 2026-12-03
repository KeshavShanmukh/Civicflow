FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 CIVICFLOW_ALLOW_NONLOOPBACK=1
WORKDIR /app
COPY . /app
RUN groupadd --system --gid 10001 civicflow \
    && useradd --system --uid 10001 --gid civicflow --no-create-home civicflow \
    && mkdir -p /app/data /app/uploads \
    && chown -R civicflow:civicflow /app/data /app/uploads
USER civicflow
EXPOSE 8000
CMD ["python", "-m", "backend", "--host", "0.0.0.0", "--port", "8000"]
