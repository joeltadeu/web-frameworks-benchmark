FROM python:3.14-slim-trixie AS builder
RUN apt-get update && apt-get install -y --no-install-recommends gcc libc6-dev
COPY requirements.txt ./
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

FROM python:3.14-slim-trixie
COPY --from=builder /install /usr/local
COPY *.py /app/

WORKDIR /app
EXPOSE 8080
# one worker process per CPU, because of the GIL
CMD ["sh", "-c", "exec granian --interface asgi --host 0.0.0.0 --port 8080 --loop uvloop --workers $(nproc) --no-ws --log-level warning main:app"]
