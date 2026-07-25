FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY pyproject.toml README.md LICENSE ./
COPY scopeguard ./scopeguard
COPY configs ./configs
COPY data ./data

RUN pip install --no-cache-dir .

EXPOSE 8000

CMD ["python", "-m", "scopeguard.proxy", "--config", "configs/proxy_local.yaml"]

