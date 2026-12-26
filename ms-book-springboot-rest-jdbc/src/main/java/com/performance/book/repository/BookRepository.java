package com.performance.book.repository;

import com.performance.book.model.Book;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

import javax.sql.DataSource;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.LocalDate;
import java.util.List;
import java.util.Optional;
import java.util.stream.Stream;

@Repository
public class BookRepository {
    private static final String SELECT =
            "select id, title, isbn, language_id, num_pages, publication_date, publisher_id from book";

    private final JdbcTemplate jdbc;
    private final JdbcTemplate streamingJdbc;

    public BookRepository(DataSource dataSource) {
        this.jdbc = new JdbcTemplate(dataSource);
        this.streamingJdbc = new JdbcTemplate(dataSource);
        // Integer.MIN_VALUE is how Connector/J is told to stream rows instead of buffering them all
        this.streamingJdbc.setFetchSize(Integer.MIN_VALUE);
    }

    public Optional<Book> findById(Long id) {
        return jdbc.query(SELECT + " where id = ?", BookRepository::mapRow, id).stream().findFirst();
    }

    public List<Book> findPage(long after, int limit) {
        return jdbc.query(SELECT + " where id > ? order by id limit ?", BookRepository::mapRow, after, limit);
    }

    public Stream<Book> findAll() {
        return streamingJdbc.queryForStream(SELECT, BookRepository::mapRow);
    }

    private static Book mapRow(ResultSet rs, int rowNum) throws SQLException {
        return Book.builder()
                .id(rs.getLong("id"))
                .isbn(rs.getString("isbn"))
                .title(rs.getString("title"))
                .publicationDate(rs.getObject("publication_date", LocalDate.class))
                .languageId(rs.getLong("language_id"))
                .publisherId(rs.getLong("publisher_id"))
                .numPages(rs.getInt("num_pages"))
                .build();
    }
}
