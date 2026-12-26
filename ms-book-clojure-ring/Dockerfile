FROM clojure:temurin-25-tools-deps-trixie-slim AS builder

WORKDIR /build
COPY deps.edn build.clj ./
RUN clojure -P && clojure -P -T:build
COPY src src
RUN clojure -T:build uber

FROM gcr.io/distroless/java25-debian13

COPY --from=builder /build/target/app.jar /app/app.jar

ENV JAVA_TOOL_OPTIONS="-XX:MaxRAMPercentage=75 -XX:+UseParallelGC -XX:+UseCompactObjectHeaders"
EXPOSE 8080
ENTRYPOINT ["java", "-jar", "/app/app.jar"]
