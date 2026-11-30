// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.alphavantage;


import io.superdurable.dexconnectors.sdk.*;

import java.time.Duration;
import java.util.function.*;

final class MarketQuery<I, O> implements Query<I, O> {
    private final AlphaVantageClient client;
    private final String operation;
    private final Function<I, java.util.Map<String, java.util.List<String>>> parameters;
    private final boolean notFound;
    private final Predicate<I> validInput;
    private final O empty;
    private final BiFunction<I, MarketData, O> decode;
    private final QueryDefinition definition;

    MarketQuery(
            AlphaVantageClient client,
            String operation,
            Predicate<I> validInput,
            Function<I, java.util.Map<String, java.util.List<String>>> parameters,
            boolean notFound,
            O empty,
            BiFunction<I, MarketData, O> decode) {
        this.client = client;
        this.operation = operation;
        this.parameters = parameters;
        this.notFound = notFound;
        this.validInput = validInput;
        this.empty = empty;
        this.decode = decode;

        definition = AlphaVantageClient.definition(operation, QueryDefinition.class);
        definition.validate();
    }

    public QueryDefinition definition() {
        return definition;
    }

    public QueryAttempt<O> invoke(Call call, I input) throws InterruptedException {
        if (!validInput.test(input))
            return branch("defect", FailureKind.VALIDATION, "invalid market query input");
        AlphaVantageResponse response = client.readMarket(call, parameters.apply(input));
        if (response.error == FailureKind.AUTHENTICATION)
            return branch(
                    "defect",
                    response.error,
                    "AlphaVantage credentials are unavailable or invalid");
        if (response.shouldRetryRequest())
            return QueryAttempt.retry(
                    failure(response.error, response.retryMessage()), response.delay);
        if (response.status == 404 && notFound)
            return branch("notFound", FailureKind.NOT_FOUND, "provider did not find the resource");
        if (response.status != 200)
            return branch(
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    "AlphaVantage rejected HTTP " + response.status);
        if (response.error == FailureKind.RESPONSE_TOO_LARGE)
            return branch(
                    "invalidResponse",
                    response.error,
                    "AlphaVantage response exceeded the configured limit");
        if (response.error != null)
            return QueryAttempt.retry(
                    failure(response.error, "AlphaVantage response was interrupted"),
                    Duration.ZERO);
        try {
            MarketData data = MarketData.parse(response.body);
            if (data.rateLimited())
                return QueryAttempt.retry(
                        failure(FailureKind.RATE_LIMIT, "Alpha Vantage rate limit notice"),
                        Duration.ZERO);
            if (data.providerRejected())
                return branch(
                        "providerRejected",
                        FailureKind.PROVIDER_REJECTION,
                        "Alpha Vantage rejected the request");
            O value = decode.apply(input, data);
            if (value == null && notFound)
                return branch("notFound", FailureKind.NOT_FOUND, "Alpha Vantage returned no data");
            return QueryAttempt.branch("found", value, Receipt.empty());
        } catch (java.io.IOException | IllegalArgumentException malformed) {
            return branch(
                    "invalidResponse",
                    FailureKind.PROTOCOL,
                    "provider returned an invalid response");
        }
    }

    private Failure failure(FailureKind kind, String message) {
        return new Failure(kind, "alphavantage", operation, message);
    }

    private QueryAttempt<O> branch(String id, FailureKind kind, String message) {
        return QueryAttempt.branch(id, empty, Receipt.empty(), failure(kind, message));
    }
}
