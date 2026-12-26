package com.performance.book.scenario;

import com.performance.book.chain.BookChains;
import com.performance.book.config.SimulationConfig;
import io.gatling.javaapi.core.ChainBuilder;
import io.gatling.javaapi.core.ScenarioBuilder;

import java.time.Duration;

import static io.gatling.javaapi.core.CoreDsl.scenario;

public class BookScenario {
    private BookScenario() {
    }

    /** Every user keeps one connection and sends the next request as soon as the last one is answered. */
    public static ScenarioBuilder build() {
        ChainBuilder request = switch (SimulationConfig.getScenario()) {
            case "byId" -> BookChains.getBookById();
            case "page" -> BookChains.getBooksPage();
            default -> throw new IllegalArgumentException("scenario must be byId or page");
        };
        return scenario("Books " + SimulationConfig.getScenario())
                .during(Duration.ofSeconds(SimulationConfig.getDurationSeconds())).on(request);
    }
}
