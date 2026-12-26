FROM elixir:1.20.5-otp-29-slim AS builder

RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates
WORKDIR /app
ENV MIX_ENV=prod
RUN mix local.hex --force && mix local.rebar --force
COPY mix.exs mix.lock ./
RUN mix deps.get --only prod
COPY config config
RUN mix deps.compile
COPY lib lib
RUN mix release

FROM debian:trixie-slim
RUN apt-get update && apt-get install -y --no-install-recommends libstdc++6 libtinfo6 libssl3t64 && rm -rf /var/lib/apt/lists/*
COPY --from=builder /app/_build/prod/rel/book_api /app

ENV LANG=C.UTF-8 RELEASE_DISTRIBUTION=none
EXPOSE 8080
CMD ["/app/bin/book_api", "start"]
