# syntax=docker/dockerfile:1

FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Copy project files first (pyproject.toml 是 pip 安装所必需的)
COPY . .

# Install dependencies using mirrors for China.
# --mount=type=cache caches pip's downloaded wheels across builds, so the big
# packages (pyarrow 62MB, duckdb 25MB, numpy/pandas) are only downloaded once.
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install -i https://pypi.tuna.tsinghua.edu.cn/simple/ .

# Create user and set permissions
RUN useradd --create-home appuser \
 && install -d -m 0755 -o appuser -g appuser /home/appuser/.tradingagents
USER appuser

WORKDIR /home/appuser/app

ENTRYPOINT ["tradingagents"]
