package com.performance.book.repository;

import io.quarkus.runtime.annotations.RegisterForReflection;
import com.performance.book.model.Book;
import io.agroal.api.AgroalDataSource;
import jakarta.enterprise.context.ApplicationScoped;
import jakarta.inject.Inject;

import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

// The MySQL driver loads its statement cache by name, which GraalVM cannot see
@RegisterForReflection(classNames = "com.mysql.cj.PerConnectionLRUFactory")
@ApplicationScoped
public class BookRepository {
    private static final String SELECT =
            "SELECT id, title, isbn, language_id, num_pages, publication_date, publisher_id FROM book";

    @Inject
    AgroalDataSource dataSource;

    public List<Book> findAll() {
        return query(SELECT, true);
    }

    public List<Book> findPage(long after, int limit) {
        return query(SELECT + " WHERE id > ? ORDER BY id LIMIT ?", false, after, limit);
    }

    public Optional<Book> findById(Long id) {
        return query(SELECT + " WHERE id = ?", false, id).stream().findFirst();
    }

    private List<Book> query(String sql, boolean stream, Object... args) {
        List<Book> books = new ArrayList<>();
        try (var con = dataSource.getConnection(); PreparedStatement ps = con.prepareStatement(sql)) {
            if (stream) {
                // Connector/J reads rows one by one instead of buffering the whole result first
                ps.setFetchSize(Integer.MIN_VALUE);
            }
            for (int i = 0; i < args.length; i++) {
                ps.setObject(i + 1, args[i]);
            }
            try (ResultSet rs = ps.executeQuery()) {
                while (rs.next()) {
                    books.add(new Book(rs.getLong("id"), rs.getString("title"), rs.getString("isbn"),
                            rs.getLong("language_id"), rs.getInt("num_pages"),
                            rs.getObject("publication_date", LocalDate.class), rs.getLong("publisher_id")));
                }
            }
        } catch (SQLException e) {
            throw new IllegalStateException(e);
        }
        return books;
    }
}
