// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.trello;

import static io.superdurable.dexconnectors.trello.TrelloClient.*;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;

import java.io.IOException;
import java.time.Duration;

abstract class CardMutation<I, O> implements Mutation<I, O> {
    final TrelloClient client;
    final String operation;
    private final MutationDefinition definition;

    CardMutation(TrelloClient client, String operation) {
        this.client = client;
        this.operation = operation;
        this.definition = mutationDefinition(operation);
    }

    @Override
    public final MutationDefinition definition() {
        return definition;
    }

    @Override
    public final String idempotencyKey(CallId id, I input) {
        return id.value();
    }

    final MutationAttempt<O> defect(O echo, String message) {
        return defect(echo, Receipt.empty(), message);
    }

    final MutationAttempt<O> defect(O echo, Receipt receipt, String message) {
        return MutationAttempt.branch(
                "defect", echo, receipt, failure(operation, FailureKind.VALIDATION, message));
    }

    final MutationAttempt<O> retry(FailureKind kind, String message, Duration delay) {
        return MutationAttempt.retry(failure(operation, kind, message), delay);
    }

    static byte[] encode(JsonNode payload) {
        try {
            return JSON.writeValueAsBytes(payload);
        } catch (IOException invalid) {
            throw new IllegalArgumentException("Trello write could not be encoded");
        }
    }
}
