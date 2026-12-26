package com.performance.book.service;

import java.util.List;
import com.performance.book.model.Book;
import com.performance.book.repository.BookRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.Limit;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.web.server.ResponseStatusException;
import reactor.core.publisher.Flux;
import reactor.core.publisher.Mono;

@Service
@RequiredArgsConstructor
public class BookService {
    private final BookRepository repository;

    public Mono<Book> findById(Long id) {
        return repository.findById(id)
                .switchIfEmpty(Mono.error(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Book Not Found")));
    }

    public Mono<List<Book>> findPage(long after, int limit) {
        return repository.findByIdGreaterThanOrderById(after, Limit.of(Math.clamp(limit, 1, 1000))).collectList();
    }

    public Flux<Book> findAll() {
        return repository.findAll();
    }
}
