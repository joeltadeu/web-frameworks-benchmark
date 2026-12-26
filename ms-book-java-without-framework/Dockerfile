FROM maven:3.10.3-eclipse-temurin-25 AS builder

WORKDIR /build
COPY pom.xml ./
COPY src ./src/
RUN --mount=type=cache,target=/root/.m2 mvn -B -q package -DskipTests

FROM gcr.io/distroless/java25-debian13

COPY --from=builder /build/target/ms-book-java-without-framework.jar /app/app.jar

ENV JAVA_TOOL_OPTIONS="-XX:MaxRAMPercentage=75 -XX:+UseParallelGC -XX:+UseCompactObjectHeaders -Dsun.net.httpserver.nodelay=true -Dsun.net.httpserver.maxIdleConnections=1000"
EXPOSE 8080
ENTRYPOINT ["java", "-jar", "/app/app.jar"]
