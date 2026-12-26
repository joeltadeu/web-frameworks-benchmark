package com.performance.book.repository;

import java.util.ArrayList;
import java.util.List;
import com.performance.book.model.Book;
import io.smallrye.mutiny.Multi;
import io.smallrye.mutiny.Uni;
import io.vertx.mutiny.sqlclient.Pool;
import io.vertx.mutiny.sqlclient.RowSet;
import io.vertx.mutiny.sqlclient.SqlConnection;
import io.vertx.mutiny.sqlclient.Tuple;
import jakarta.enterprise.context.ApplicationScoped;
import jakarta.inject.Inject;

@ApplicationScoped
public class BookRepository {
    private static final String SELECT =
            "SELECT id, title, isbn, language_id, num_pages, publication_date, publisher_id FROM book";

    @Inject
    Pool client;

    // Server-side cursor, 1000 rows at a time, so the table is never held in memory
    public Multi<Book> findAll() {
        return Multi.createFrom().resourceFromUni(client::getConnection,
                        con -> con.prepare(SELECT).onItem()
                                .transformToMulti(statement -> statement.createStream(1000).toMulti()))
                .withFinalizer(SqlConnection::close)
                .map(Book::from);
    }

    public Uni<List<Book>> findPage(long after, int limit) {
        return client.preparedQuery(SELECT + " WHERE id > ? ORDER BY id LIMIT ?").execute(Tuple.of(after, limit))
                .map(rows -> {
                    // rows.stream() fails with a ClassCastException in this client version
                    List<Book> books = new ArrayList<>(rows.size());
                    rows.forEach(row -> books.add(Book.from(row)));
                    return books;
                });
    }

    public Uni<Book> findById(Long id) {
        return client.preparedQuery(SELECT + " WHERE id = ?").execute(Tuple.of(id))
                .map(RowSet::iterator)
                .map(rows -> rows.hasNext() ? Book.from(rows.next()) : null);
    }
}
