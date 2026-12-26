FROM maven:3.10.3-eclipse-temurin-27 AS builder

WORKDIR /build
COPY pom.xml ./
COPY src ./src/
RUN --mount=type=cache,target=/root/.m2 mvn -B -q package -DskipTests

# distroless has no Java 27 image yet
FROM eclipse-temurin:27-jre

COPY --from=builder /build/target/ms-book-helidon-rest-jdbc.jar /app/app.jar
COPY --from=builder /build/target/libs /app/libs

ENV JAVA_TOOL_OPTIONS="-XX:MaxRAMPercentage=75 -XX:+UseParallelGC -XX:+UseCompactObjectHeaders"
EXPOSE 8080
ENTRYPOINT ["java", "-jar", "/app/app.jar"]
