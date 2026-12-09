FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app

COPY pyproject.toml README.md ./
COPY chatbot ./chatbot
RUN pip install --no-cache-dir .

RUN useradd --create-home app && mkdir -p /app/data && chown app /app/data
USER app
ENV INDEX_PATH=/app/data/index.json

EXPOSE 8000
CMD ["uvicorn", "chatbot.main:get_app", "--factory", "--host", "0.0.0.0", "--port", "8000"]
