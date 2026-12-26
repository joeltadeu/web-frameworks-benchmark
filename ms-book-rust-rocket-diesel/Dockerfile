FROM rust:1.100-slim-trixie AS builder

RUN apt-get update && apt-get install -y --no-install-recommends default-libmysqlclient-dev pkg-config
WORKDIR /build
COPY Cargo.toml Cargo.lock ./
COPY src ./src
ENV RUSTFLAGS="-C target-cpu=x86-64-v3"
RUN --mount=type=cache,target=/usr/local/cargo/registry cargo build --release --locked

FROM debian:trixie-slim
RUN apt-get update && apt-get install -y --no-install-recommends libmariadb3 && rm -rf /var/lib/apt/lists/*
COPY --from=builder /build/target/release/ms-book-rust-rocket-diesel /app/ms-book-rust-rocket-diesel

EXPOSE 8080
ENTRYPOINT ["/app/ms-book-rust-rocket-diesel"]
