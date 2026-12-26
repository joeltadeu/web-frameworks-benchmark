# Book API :: Spring Boot and GraalVM Native Image

## 📋  Overview

Microservice responsible to manager books providing endpoints to get a list of books and retrieve a book by Id. 

---

## ️🗄️ Entity Relationship Diagram (ERD)
![Alt text](../books-assets/der/books-schema.png?raw=true "Books ERD")

> :information_source: Project to create the book database [book-database](../book-database)

---

## 📚 API Endpoints

### Retrieve Book by ID
- **Endpoint:** `GET /v1/books/{id}`
- **Description:** Fetches details of a specific book by its ID.
    - **Response:** `200 OK` with a JSON object of the book.

Response Example:
```json
{
  "id": 1,
  "title": "The World's First Love: Mary  Mother of God",
  "isbn": "8987059752",
  "languageId": 2,
  "numPages": 276,
  "publicationDate": "1996-09-01",
  "publisherId": 1010
}
```

### Retrieve All books
- **Endpoint:** `GET /v1/books`
- **Description:**  Return list of books.
    - **Response:** `200 OK` with a list of books.

Response Example:
````json lines
[
  {
    "id": 1,
    "title": "The World's First Love: Mary  Mother of God",
    "isbn": "8987059752",
    "languageId": 2,
    "numPages": 276,
    "publicationDate": "1996-09-01",
    "publisherId": 1010
  },
  {
    "id": 2,
    "title": "The Illuminati",
    "isbn": "20049130001",
    "languageId": 1,
    "numPages": 352,
    "publicationDate": "2004-10-04",
    "publisherId": 1967
  },
  {
    "id": 3,
    "title": "The Servant Leader",
    "isbn": "23755004321",
    "languageId": 1,
    "numPages": 128,
    "publicationDate": "2003-03-11",
    "publisherId": 1967
  }
]
````

## 📘 Documentation & Testing

### Postman Collection

A **Postman collection** is provided to test all APIs.
- Location: [/books-assets/postman/books.postman_collection.json](/books-assets/postman/books.postman_collection.json)

---

## 🔨 Build Project & Running Locally

To build the entire project using Maven:

```bash
mvn clean install
```

### Running Locally
To run a microservice locally using the command:

```bashbash
mvn spring-boot:run
```

### Running as a Container

Microservice includes a **Dockerfile** to build a lightweight, secure container image using [Distroless](https://github.com/GoogleContainerTools/distroless).

```dockerfile
FROM maven:3.9.12-eclipse-temurin-25-alpine AS builder

WORKDIR /tmp

# Copy dependency descriptor first to leverage Docker layer caching
COPY pom.xml ./

# Copy source code
COPY src ./src/

# Build with optimizations
RUN mvn clean package -DskipTests -B

FROM gcr.io/distroless/java25-debian13 AS runtime

COPY --from=builder /tmp/target/*.jar /app/app.jar

ARG PROFILE

# Ports exposing
EXPOSE 8080

ENTRYPOINT ["java","-jar","/app/app.jar"]

```

Execute the command below to build the docker image

```bash
docker build -f Dockerfile -t ms-book-springboot-native:1.0.0 .
```

Execute the command below to run the container individually (requires database setup):

```bash
docker run -p 8080:8080 -i -t ms-book-springboot-native:1.0.0
```

### Docker Compose

Build and run containers

```bash
docker-compose up --build
```

Stop containers
```
docker compose down --rmi all --volumes --remove-orphans
```
---

## 📊 Monitoring

Monitoring ensures the health and performance of the microservices.

### Prometheus

**Prometheus** is an open-source systems monitoring and alerting toolkit. It scrapes and stores metrics as time series data.

The microservice exposes metrics using the following configuration:

```properties
management.endpoints.web.base-path=/actuator
management.endpoints.web.exposure.include=health, prometheus, metrics
management.endpoint.health.show-details=always
management.endpoint.metrics.access=unrestricted
management.endpoint.prometheus.access=unrestricted
```
Access Prometheus at http://localhost:9090

![Alt text](../books-assets/prometheus/graph.png "Prometheus Query Example")

---

### Grafana

**Grafana** is an open-source analytics and interactive visualization platform. It connects to Prometheus to create rich dashboards for monitoring system metrics.

- Access: http://localhost:3000
- Username: `admin`
- Password: `admin`

![Alt text](../books-assets/grafana/dashboard.png "Grafana Dashboard Example")

---

## 🧪 Tests

### 🧩 Unit tests

Execute the unit tests using the command bellow:
```bash
mvn test 
```

### ⚡ Performance tests

Gatling is a powerful open-source load testing tool designed to analyze and measure the performance of web applications. It allows developers and testers to simulate a large number of users interacting with a system, providing detailed reports and metrics on response times, throughput, and error rates.

Execute the performance tests using the command bellow:

```bash
mvn mvn gatling:test 
              -Dgatling.simulationClass=com.performance.book.simulation.BookLoadSimulation  
              -DbookUrl=http://localhost:8080 
              -Dusers=10  
              -DdurationMinutes=10
```
**Parameters:**
- `simulationClass`: Gatling simulation class
- `bookUrl`: Book service URL
- `users`: Number of virtual users
- `durationMinutes`: Test duration

![Alt text](__assets/images/gatling-results.png?raw=true "Gatling Test Results Example")

--- 

## 🛠️ Stack

- Java 25
- GraalVM
- Spring Boot 4.2.1
- Spring Data JPA
- MySQL 8.4
- Grafana
- Prometheus

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](https://mit-license.org/) file for details.

---