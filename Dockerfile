FROM python:3.11-slim AS base
WORKDIR /app
COPY . .
RUN pip install fastapi uvicorn

FROM python:3.11-slim
WORKDIR /app
COPY --from=base /usr/local /usr/local
COPY . .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
