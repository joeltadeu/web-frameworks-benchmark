package com.performance.book.repository;

import com.performance.book.model.Book;
import org.springframework.data.domain.Limit;
import org.springframework.data.r2dbc.repository.R2dbcRepository;
import org.springframework.stereotype.Repository;
import reactor.core.publisher.Flux;

@Repository
public interface BookRepository extends R2dbcRepository<Book, Long> {
    Flux<Book> findByIdGreaterThanOrderById(long after, Limit limit);
}
