package com.performance.book.repository;

import com.performance.book.model.Book;
import io.micronaut.data.annotation.Query;
import io.micronaut.data.jdbc.annotation.JdbcRepository;
import io.micronaut.data.model.query.builder.sql.Dialect;
import io.micronaut.data.repository.CrudRepository;

import java.util.List;

@JdbcRepository(dialect = Dialect.MYSQL)
public interface BookRepository extends CrudRepository<Book, Long> {

    @Query("SELECT * FROM book WHERE id > :after ORDER BY id LIMIT :limit")
    List<Book> findPage(long after, int limit);
}
