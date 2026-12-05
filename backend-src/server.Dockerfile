# prebuild
FROM python:3.14-slim-bookworm AS builder

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# final
FROM python:3.14-slim-bookworm

WORKDIR /app

COPY --from=builder /install /usr/local
COPY src/ src/

EXPOSE 10000
CMD ["fastapi", "run", "src/main.py", "--host", "0.0.0.0", "--port", "10000"]
