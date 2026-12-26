package com.performance.book.repository;

import com.performance.book.model.Book;
import io.micronaut.core.annotation.NonNull;
import io.micronaut.data.annotation.Query;
import io.micronaut.data.model.query.builder.sql.Dialect;
import io.micronaut.data.r2dbc.annotation.R2dbcRepository;
import io.micronaut.data.repository.reactive.ReactorPageableRepository;
import jakarta.validation.constraints.NotNull;
import reactor.core.publisher.Flux;
import reactor.core.publisher.Mono;


@R2dbcRepository(dialect = Dialect.MYSQL)
public interface BookRepository extends ReactorPageableRepository<Book, Long> {

    @NonNull
    @Override
    Mono<Book> findById(@NonNull @NotNull Long id);

    @NonNull
    @Override
    Flux<Book> findAll();

    @Query("SELECT * FROM book WHERE id > :after ORDER BY id LIMIT :limit")
    Flux<Book> findPage(long after, int limit);
}
