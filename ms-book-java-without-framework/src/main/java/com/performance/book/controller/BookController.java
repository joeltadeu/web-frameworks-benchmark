package com.performance.book.controller;

import com.performance.book.config.MetricsConfig;
import com.performance.book.model.Book;
import com.performance.book.service.BookService;
import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpHandler;
import jakarta.json.Json;
import jakarta.json.JsonObject;
import jakarta.json.JsonReader;
import jakarta.json.stream.JsonGenerator;
import jakarta.json.stream.JsonGeneratorFactory;

import java.io.IOException;
import java.io.OutputStream;
import java.io.StringReader;
import java.io.StringWriter;
import java.nio.charset.StandardCharsets;
import java.sql.SQLException;
import java.time.LocalDate;
import java.util.Optional;
import java.util.regex.Pattern;

public class BookController implements HttpHandler {
    private static final Pattern BOOK_PATH = Pattern.compile("/v1/books/\\d{1,18}");
    private static final JsonGeneratorFactory JSON = Json.createGeneratorFactory(null);

    private final BookService service;

    public BookController(BookService service) {
        this.service = service;
    }

    @Override
    public void handle(HttpExchange exchange) throws IOException {
        String method = exchange.getRequestMethod();
        String path = exchange.getRequestURI().getPath();

        int statusCode = 500;

        try {
            switch (method) {
                case "POST" -> statusCode = handlePost(exchange, path);
                case "GET" -> statusCode = handleGet(exchange, path);
                case "PUT" -> statusCode = handlePut(exchange, path);
                case "DELETE" -> statusCode = handleDelete(exchange, path);
                default -> {
                    sendResponse(exchange, 405, createErrorJson("Method not allowed"));
                    statusCode = 405;
                }
            }
        } catch (Exception e) {
            e.printStackTrace();
            // Increment error counter
            MetricsConfig.errorsTotal.labels("exception", method).inc();
            sendResponse(exchange, 500, createErrorJson("Internal server error: " + e.getMessage()));
        } finally {
            // Increment request counter
            // One label per route: labelling by id would create a counter for every book
            String route = path.startsWith("/v1/books/") ? "/v1/books/{id}" : "/v1/books";
            MetricsConfig.httpRequestsTotal.labels(method, route, String.valueOf(statusCode)).inc();
        }
    }

    private int handlePost(HttpExchange exchange, String path) throws IOException, SQLException {
        if (!path.equals("/v1/books")) {
            sendResponse(exchange, 404, createErrorJson("Not found"));
            return 404;
        }

        String requestBody = new String(exchange.getRequestBody().readAllBytes(), StandardCharsets.UTF_8);

        try {
            Book book = parseBookFromJson(requestBody);
            Book createdBook = service.createBook(book);

            String responseJson = bookToJson(createdBook);
            sendResponse(exchange, 201, responseJson);
            return 201;
        } catch (IllegalArgumentException e) {
            MetricsConfig.errorsTotal.labels("validation", "POST").inc();
            sendResponse(exchange, 400, createErrorJson(e.getMessage()));
            return 400;
        }
    }

    private int handleGet(HttpExchange exchange, String path) throws IOException, SQLException {
        if (path.equals("/v1/books")) {
            return handleList(exchange);
        } else if (BOOK_PATH.matcher(path).matches()) {
            Long id = extractIdFromPath(path);
            Optional<Book> book = service.getBookById(id);

            if (book.isPresent()) {
                String responseJson = bookToJson(book.get());
                sendResponse(exchange, 200, responseJson);
                return 200;
            } else {
                sendResponse(exchange, 404, createErrorJson("Book not found"));
                return 404;
            }
        } else {
            sendResponse(exchange, 404, createErrorJson("Not found"));
            return 404;
        }
    }

    private int handlePut(HttpExchange exchange, String path) throws IOException, SQLException {
        if (!BOOK_PATH.matcher(path).matches()) {
            sendResponse(exchange, 404, createErrorJson("Not found"));
            return 404;
        }

        Long id = extractIdFromPath(path);
        String requestBody = new String(exchange.getRequestBody().readAllBytes(), StandardCharsets.UTF_8);

        try {
            Book book = parseBookFromJson(requestBody);
            boolean updated = service.updateBook(id, book);

            if (updated) {
                sendResponse(exchange, 200, "");
                return 200;
            } else {
                sendResponse(exchange, 404, createErrorJson("Book not found"));
                return 404;
            }
        } catch (IllegalArgumentException e) {
            MetricsConfig.errorsTotal.labels("validation", "PUT").inc();
            sendResponse(exchange, 400, createErrorJson(e.getMessage()));
            return 400;
        }
    }

    private int handleDelete(HttpExchange exchange, String path) throws IOException, SQLException {
        if (!BOOK_PATH.matcher(path).matches()) {
            sendResponse(exchange, 404, createErrorJson("Not found"));
            return 404;
        }

        Long id = extractIdFromPath(path);
        boolean deleted = service.deleteBook(id);

        if (deleted) {
            sendResponse(exchange, 204, "");
            return 204;
        } else {
            sendResponse(exchange, 404, createErrorJson("Book not found"));
            return 404;
        }
    }

    private Book parseBookFromJson(String json) {
        JsonReader reader = Json.createReader(new StringReader(json));
        JsonObject jsonObject = reader.readObject();

        Book book = new Book();
        book.setTitle(jsonObject.getString("title"));
        book.setIsbn(jsonObject.getString("isbn"));
        book.setLanguageId(jsonObject.getJsonNumber("languageId").longValue());
        book.setNumPages(jsonObject.getInt("numPages"));
        book.setPublicationDate(LocalDate.parse(jsonObject.getString("publicationDate")));
        book.setPublisherId(jsonObject.getJsonNumber("publisherId").longValue());

        return book;
    }

    /** One page with ?after=&limit=, otherwise every book, written row by row. */
    private int handleList(HttpExchange exchange) throws IOException, SQLException {
        Integer limit = null;
        long after = 0;
        try {
            String query = exchange.getRequestURI().getQuery();
            for (String pair : query == null ? new String[0] : query.split("&")) {
                if (pair.startsWith("limit=")) {
                    limit = Math.clamp(Long.parseLong(pair.substring(6)), 1, 1000);
                } else if (pair.startsWith("after=")) {
                    after = Long.parseLong(pair.substring(6));
                }
            }
        } catch (NumberFormatException e) {
            sendResponse(exchange, 400, createErrorJson("after and limit must be numbers"));
            return 400;
        }

        if (limit != null) {
            StringWriter json = new StringWriter();
            try (JsonGenerator generator = JSON.createGenerator(json)) {
                generator.writeStartArray();
                service.getBooks(after, limit).forEach(book -> writeBook(generator, book));
                generator.writeEnd();
            }
            sendResponse(exchange, 200, json.toString());
            return 200;
        }

        exchange.getResponseHeaders().set("Content-Type", "application/json");
        exchange.sendResponseHeaders(200, 0);
        try (JsonGenerator generator = JSON.createGenerator(exchange.getResponseBody())) {
            generator.writeStartArray();
            service.forEachBook(book -> writeBook(generator, book));
            generator.writeEnd();
        }
        return 200;
    }

    private String bookToJson(Book book) {
        StringWriter json = new StringWriter();
        try (JsonGenerator generator = JSON.createGenerator(json)) {
            writeBook(generator, book);
        }
        return json.toString();
    }

    private static void writeBook(JsonGenerator generator, Book book) {
        generator.writeStartObject()
                .write("id", book.getId())
                .write("title", book.getTitle())
                .write("isbn", book.getIsbn())
                .write("languageId", book.getLanguageId())
                .write("numPages", book.getNumPages())
                .write("publicationDate", book.getPublicationDate().toString())
                .write("publisherId", book.getPublisherId())
                .writeEnd();
    }

    private String createErrorJson(String message) {
        JsonObject error = Json.createObjectBuilder()
                .add("error", message)
                .build();
        return error.toString();
    }

    private Long extractIdFromPath(String path) {
        String[] parts = path.split("/");
        return Long.parseLong(parts[parts.length - 1]);
    }

    private void sendResponse(HttpExchange exchange, int statusCode, String response) throws IOException {
        exchange.getResponseHeaders().set("Content-Type", "application/json");

        byte[] responseBytes = response.getBytes(StandardCharsets.UTF_8);
        exchange.sendResponseHeaders(statusCode, responseBytes.length);

        try (OutputStream os = exchange.getResponseBody()) {
            os.write(responseBytes);
        }
    }
}
