package com.performance.book.service;

import com.performance.book.model.Book;
import com.performance.book.repository.BookRepository;
import jakarta.persistence.EntityManagerFactory;
import lombok.RequiredArgsConstructor;
import org.hibernate.SessionFactory;
import org.springframework.data.domain.Limit;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.web.server.ResponseStatusException;

import java.util.List;
import java.util.stream.Stream;

@Service
@RequiredArgsConstructor
public class BookService {
    private final BookRepository repository;
    private final EntityManagerFactory entityManagerFactory;

    public Book findById(Long id) {
        return repository.findById(id)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Book Not Found"));
    }

    public List<Book> findPage(long after, int limit) {
        return repository.findByIdGreaterThanOrderById(after, Limit.of(Math.clamp(limit, 1, 1000)));
    }

    // Stateless session: no persistence context, so a million entities are not kept in memory
    public Stream<Book> findAll() {
        var session = entityManagerFactory.unwrap(SessionFactory.class).openStatelessSession();
        return session.createSelectionQuery("from Book", Book.class)
                .setFetchSize(Integer.MIN_VALUE)
                .getResultStream()
                .onClose(session::close);
    }
}
