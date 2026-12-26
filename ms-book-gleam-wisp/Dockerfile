FROM erlang:29-slim AS builder
COPY --from=ghcr.io/gleam-lang/gleam:v1.19.2-scratch /bin/gleam /bin/gleam

RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates
WORKDIR /app
COPY gleam.toml manifest.toml ./
RUN gleam deps download
COPY src src
RUN gleam export erlang-shipment

FROM erlang:29-slim
COPY --from=builder /app/build/erlang-shipment /app

EXPOSE 8080
ENTRYPOINT ["/app/entrypoint.sh", "run"]
