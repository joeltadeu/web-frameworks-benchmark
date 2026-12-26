FROM maven:3.10.3-eclipse-temurin-25

WORKDIR /tests
COPY pom.xml ./
COPY src ./src
RUN --mount=type=cache,target=/root/.m2 mvn -B -q test-compile \
    org.apache.maven.plugins:maven-dependency-plugin:3.9.0:copy-dependencies -DoutputDirectory=target/libs

# Runs Gatling without Maven, so each test starts in about a second
ENTRYPOINT ["java", "-Xmx4g", "--add-opens=java.base/java.lang=ALL-UNNAMED", "-cp", "target/test-classes:target/libs/*"]
CMD ["io.gatling.app.Gatling", "-s", "com.performance.book.simulation.BookLoadSimulation"]
