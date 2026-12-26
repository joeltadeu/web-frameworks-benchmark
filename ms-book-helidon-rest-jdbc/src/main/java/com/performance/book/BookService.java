package com.performance.book;

import io.helidon.common.context.Contexts;
import io.helidon.common.media.type.MediaTypes;
import io.helidon.config.Config;
import io.helidon.dbclient.DbClient;
import io.helidon.http.NotFoundException;
import io.helidon.webserver.http.HttpRules;
import io.helidon.webserver.http.HttpService;
import io.helidon.webserver.http.ServerRequest;
import io.helidon.webserver.http.ServerResponse;
import jakarta.json.Json;
import jakarta.json.stream.JsonGenerator;
import jakarta.json.stream.JsonGeneratorFactory;

import java.io.ByteArrayOutputStream;
import java.lang.System.Logger;
import java.util.Map;

/**
 * An {@link HttpService} that uses {@link DbClient}.
 */
public class BookService implements HttpService {

    private static final Logger LOGGER = System.getLogger(BookService.class.getName());
    private static final JsonGeneratorFactory JSON_FACTORY = Json.createGeneratorFactory(Map.of());

    private final DbClient dbClient;

    /**
     * Create a new Pokémon service with a DB client.
     */
    BookService() {
        Config config = Config.global().get("db");
        this.dbClient = Contexts.globalContext()
                .get(DbClient.class)
                .orElseGet(() -> DbClient.create(config));

    }


    @Override
    public void routing(HttpRules rules) {
        rules.get("/", this::index)
                // List all Books
                .get("/books", this::listBooks)
                // Get Book by name
                .get("/books/{id}", this::getBookById);
    }

    /**
     * Return index page.
     *
     * @param request  the server request
     * @param response the server response
     */
    private void index(ServerRequest request, ServerResponse response) {
        response.headers().contentType(MediaTypes.TEXT_PLAIN);
        response.send("""
                Book JDBC Example:
                     GET /v1/books             - List all books
                     GET /v1/books/{id}        - Get book by id
                """);
    }


    /**
     * One page with ?after=&limit=, otherwise every book. Rows are written as they are read,
     * so the table is never held in memory.
     *
     * @param request  the server request
     * @param response the server response
     */
    private void listBooks(ServerRequest request, ServerResponse response) {
        var limit = request.query().first("limit").asOptional().map(Integer::parseInt);
        var books = limit.isPresent()
                ? dbClient.execute().createNamedQuery("select-books-page")
                        .addParam(Long.parseLong(request.query().first("after").orElse("0")))
                        .addParam(Math.clamp(limit.get(), 1, 1000))
                        .execute()
                : dbClient.execute().namedQuery("select-all-books");

        response.headers().contentType(MediaTypes.APPLICATION_JSON);
        try (books; JsonGenerator json = JSON_FACTORY.createGenerator(response.outputStream())) {
            json.writeStartArray();
            books.map(row -> row.as(Book.class)).forEach(book -> writeBook(json, book));
            json.writeEnd();
        }
    }

    private static void writeBook(JsonGenerator json, Book book) {
        json.writeStartObject()
                .write("id", book.id())
                .write("title", book.title())
                .write("isbn", book.isbn())
                .write("languageId", book.languageId())
                .write("numPages", book.numPages())
                .write("publicationDate", book.publicationDate().toString())
                .write("publisherId", book.publisherId())
                .writeEnd();
    }

    /**
     * Get a single Book by id.
     *
     * @param request  server request
     * @param response server response
     */
    private void getBookById(ServerRequest request, ServerResponse response) {
        int bookId = Integer.parseInt(request.path()
                .pathParameters()
                .get("id"));

        Book book = dbClient.execute().createNamedGet("select-book-by-id")
                .addParam("id", bookId)
                .execute()
                .orElseThrow(() -> new NotFoundException("Book " + bookId + " not found"))
                .as(Book.class);

        var body = new ByteArrayOutputStream(256);
        try (JsonGenerator json = JSON_FACTORY.createGenerator(body)) {
            writeBook(json, book);
        }
        response.headers().contentType(MediaTypes.APPLICATION_JSON);
        response.send(body.toByteArray());
    }
}
