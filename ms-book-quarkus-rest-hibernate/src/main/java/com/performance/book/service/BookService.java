package com.performance.book.service;

import com.performance.book.model.Book;
import com.performance.book.repository.BookRepository;
import jakarta.enterprise.context.ApplicationScoped;
import jakarta.inject.Inject;
import org.hibernate.StatelessSession;

import java.util.List;
import java.util.Optional;

@ApplicationScoped
public class BookService {

    private final BookRepository repository;
    private final StatelessSession session;

    @Inject
    public BookService(BookRepository repository, StatelessSession session) {
        this.repository = repository;
        this.session = session;
    }

    public Optional<Book> findById(Long id) {
        return repository.findByIdOptional(id);
    }

    public List<Book> findPage(long after, int limit) {
        return repository.find("id > ?1 order by id", after).page(0, Math.clamp(limit, 1, 1000)).list();
    }

    // Stateless session: a million entities without persistence context snapshots
    public List<Book> findAll() {
        return session.createSelectionQuery("from Book", Book.class).setFetchSize(Integer.MIN_VALUE).getResultList();
    }
}
