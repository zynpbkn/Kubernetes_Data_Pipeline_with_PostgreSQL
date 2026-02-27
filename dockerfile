FROM python:3.12-slim AS base

WORKDIR /app
COPY requirements.txt ./requirements.txt
RUN pip install --upgrade pip && \
    pip install --prefix=/install --no-cache-dir -r requirements.txt


FROM python:3.12-slim AS production

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

COPY --from=base /install /usr/local

RUN useradd -m -u 1000 appuser
USER appuser

COPY --chown=appuser:appuser . .

CMD ["python", "data_cleaner.py"]