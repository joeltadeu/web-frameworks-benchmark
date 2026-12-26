FROM maven:3.10.3-eclipse-temurin-25 AS builder

WORKDIR /build
COPY pom.xml ./
COPY src ./src/
RUN --mount=type=cache,target=/root/.m2 mvn -B -q package -DskipTests

FROM gcr.io/distroless/java25-debian13

COPY --from=builder /build/target/ms-book*.jar /app/app.jar

# 60% instead of 75%: the full list is also copied into off-heap network buffers, and 75% exceeded the 2 GB limit
ENV JAVA_TOOL_OPTIONS="-XX:MaxRAMPercentage=60 -XX:+UseParallelGC -XX:+UseCompactObjectHeaders"
EXPOSE 8080
ENTRYPOINT ["java", "-jar", "/app/app.jar"]
