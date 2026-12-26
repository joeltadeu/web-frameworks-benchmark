package com.performance.book.controller;

import com.performance.book.model.Book;
import com.performance.book.service.BookService;
import io.smallrye.mutiny.Multi;
import io.smallrye.mutiny.Uni;
import tools.jackson.databind.ObjectMapper;
import org.jboss.resteasy.reactive.RestMulti;
import jakarta.ws.rs.DefaultValue;
import jakarta.ws.rs.GET;
import jakarta.ws.rs.NotFoundException;
import jakarta.ws.rs.Path;
import jakarta.ws.rs.PathParam;
import jakarta.ws.rs.Produces;
import jakarta.ws.rs.QueryParam;
import jakarta.ws.rs.core.MediaType;

@Path("/v1/books")
@Produces(MediaType.APPLICATION_JSON)
public class BookController {

    private final BookService service;
    private final ObjectMapper mapper;

    public BookController(BookService service, ObjectMapper mapper) {
        this.service = service;
        this.mapper = mapper;
    }

    @GET
    @Path("/{id}")
    public Uni<Book> findById(@PathParam("id") Long id) {
        return service.findById(id).onItem().ifNull().failWith(NotFoundException::new);
    }

    // A page is written once as a list; as a Multi, every book would be its own network write
    @GET
    public Multi<byte[]> find(@QueryParam("after") @DefaultValue("0") long after, @QueryParam("limit") Integer limit) {
        return limit == null
                ? RestMulti.fromMultiData(service.findAll().map(mapper::writeValueAsBytes)).encodeAsJsonArray(true).build()
                : RestMulti.fromMultiData(service.findPage(after, limit).map(mapper::writeValueAsBytes).toMulti())
                        .encodeAsJsonArray(false).build();
    }
}
