FROM container-registry.oracle.com/graalvm/native-image:25 AS builder

COPY --from=maven:3.10.3-eclipse-temurin-25 /usr/share/maven /usr/share/maven

WORKDIR /build
COPY . ./
# Optimises for the traffic recorded in default.iprof.gz; "benchmark/run.py --profile" records it again
ARG OPTIMIZE="-O3 --pgo=/build/default.iprof"
ENV NATIVE_IMAGE_OPTIONS=$OPTIMIZE
RUN gzip -dkf default.iprof.gz
RUN --mount=type=cache,target=/root/.m2 /usr/share/maven/bin/mvn -B -q package -Dpackaging=native-image -Dmicronaut.aot.enabled=true -DskipTests

FROM gcr.io/distroless/java-base-debian13

COPY --from=builder /build/target/ms-book-micronaut-native /app/app

EXPOSE 8080
ENTRYPOINT ["/app/app", "-Xmx1536m"]
