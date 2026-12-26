package com.performance.book.chain;

import com.performance.book.config.SimulationConfig;
import io.gatling.javaapi.core.ChainBuilder;

import java.util.concurrent.ThreadLocalRandom;

import static io.gatling.javaapi.core.CoreDsl.exec;
import static io.gatling.javaapi.http.HttpDsl.http;
import static io.gatling.javaapi.http.HttpDsl.status;

public class BookChains {
    private BookChains() {
    }

    /** A different random book every time, so no service can answer from a single hot row. */
    public static ChainBuilder getBookById() {
        return exec(http("Get book by id")
                .get(session -> "/v1/books/" + randomId())
                .check(status().is(200)));
    }

    public static ChainBuilder getBooksPage() {
        int size = SimulationConfig.getPageSize();
        return exec(http("Get page of books")
                .get(session -> "/v1/books?after=" + (randomId() - 1) + "&limit=" + size)
                .check(status().is(200)));
    }

    private static int randomId() {
        return ThreadLocalRandom.current().nextInt(SimulationConfig.getTotalBooks()) + 1;
    }
}
