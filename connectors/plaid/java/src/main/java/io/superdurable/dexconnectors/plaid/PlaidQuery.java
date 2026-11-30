// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.plaid;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;

import java.time.Duration;
import java.util.function.*;

final class PlaidQuery<I, O> implements Query<I, O> {
    private final PlaidClient client;
    private final String operation, path, protocolMessage;
    private final Predicate<I> validInput;
    private final O empty;
    private final BiFunction<I, JsonNode, O> decode;
    private final QueryDefinition definition;

    PlaidQuery(
            PlaidClient client,
            String operation,
            String path,
            Predicate<I> validInput,
            O empty,
            BiFunction<I, JsonNode, O> decode,
            String protocolMessage) {
        this.client = client;
        this.operation = operation;
        this.path = path;
        this.validInput = validInput;
        this.empty = empty;
        this.decode = decode;
        this.protocolMessage = protocolMessage;
        definition = PlaidClient.definition(operation, QueryDefinition.class);
        definition.validate();
    }

    public QueryDefinition definition() {
        return definition;
    }

    public QueryAttempt<O> invoke(Call call, I input) throws InterruptedException {
        if (!validInput.test(input))
            return branch(
                    "defect", FailureKind.VALIDATION, "Item ID must be 1–128 URL-safe characters");
        PlaidResponse response = client.postItem(call, path);
        if (response.error == FailureKind.AUTHENTICATION)
            return branch("defect", response.error, "Plaid credentials are unavailable or invalid");
        if (response.shouldRetryRequest())
            return QueryAttempt.retry(
                    failure(response.error, response.retryMessage()), response.delay);
        if (response.status == 404 || response.outcome.absent())
            return branch("notFound", FailureKind.NOT_FOUND, "Plaid did not expose the Item");
        if (response.status != 200)
            return branch(
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    "Plaid rejected HTTP " + response.status);
        if (response.error == FailureKind.RESPONSE_TOO_LARGE)
            return branch(
                    "invalidResponse",
                    response.error,
                    "Plaid response exceeded the configured limit");
        if (response.error != null)
            return QueryAttempt.retry(
                    failure(response.error, "Plaid response was interrupted"), Duration.ZERO);
        O value = decode.apply(input, response.fields);
        return value == null
                ? branch("invalidResponse", FailureKind.PROTOCOL, protocolMessage)
                : QueryAttempt.branch("found", value, Receipt.empty());
    }

    private Failure failure(FailureKind kind, String message) {
        return new Failure(kind, "plaid", operation, message);
    }

    private QueryAttempt<O> branch(String id, FailureKind kind, String message) {
        return QueryAttempt.branch(id, empty, Receipt.empty(), failure(kind, message));
    }
}
