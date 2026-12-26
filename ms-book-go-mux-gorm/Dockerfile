FROM golang:1.27-trixie AS builder

WORKDIR /app
COPY go.mod go.sum ./
RUN go mod download
COPY . .
RUN CGO_ENABLED=0 GOAMD64=v3 go build -trimpath -ldflags="-s -w" -o main .

FROM gcr.io/distroless/static-debian13
COPY --from=builder /app/main /app/main

EXPOSE 8080
ENTRYPOINT ["/app/main"]
