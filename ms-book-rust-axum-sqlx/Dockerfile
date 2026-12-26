FROM rust:1.100-slim-trixie AS builder

WORKDIR /build
COPY Cargo.toml Cargo.lock ./
COPY src ./src
ENV RUSTFLAGS="-C target-cpu=x86-64-v3"
RUN --mount=type=cache,target=/usr/local/cargo/registry cargo build --release --locked

FROM debian:trixie-slim
COPY --from=builder /build/target/release/ms-book-rust-axum-sqlx /app/ms-book-rust-axum-sqlx

EXPOSE 8080
ENTRYPOINT ["/app/ms-book-rust-axum-sqlx"]
