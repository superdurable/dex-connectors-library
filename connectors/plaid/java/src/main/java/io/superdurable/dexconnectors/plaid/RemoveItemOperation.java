// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.plaid;

import io.superdurable.dexconnectors.sdk.*;

import java.time.Duration;
import java.util.Arrays;

final class RemoveItemOperation implements Mutation<RemoveItemInput, ItemRemoval> {
    private final PlaidClient client;
    private final MutationDefinition definition;

    RemoveItemOperation(PlaidClient client) {
        this.client = client;
        this.definition = PlaidClient.definition("removeItem", MutationDefinition.class);
        definition.validate();
    }

    public MutationDefinition definition() {
        return definition;
    }

    public String idempotencyKey(CallId id, RemoveItemInput input) {
        return id.value();
    }

    public MutationAttempt<ItemRemoval> invoke(Call call, RemoveItemInput input)
            throws InterruptedException {
        PlaidResponse response = client.postItem(call, "/item/remove");
        if (response.error == FailureKind.AUTHENTICATION)
            return branch("defect", response.error, "Plaid credentials are unavailable or invalid");
        if (response.shouldRetryRequest())
            return MutationAttempt.retry(
                    failure(response.error, response.retryMessage()), response.delay);
        if (response.outcome.absent()) return removed();
        if (response.status != 200) {
            if (Arrays.asList(400, 401, 403, 404, 411, 413, 414, 415, 422).contains(response.status)
                    && response.outcome.rejected())
                return branch(
                        "providerRejected",
                        FailureKind.PROVIDER_REJECTION,
                        "Plaid rejected HTTP " + response.status);
            return MutationAttempt.retry(
                    failure(FailureKind.TRANSPORT, "Plaid Item removal outcome is unknown"),
                    Duration.ZERO);
        }
        if (response.error != null)
            return MutationAttempt.retry(
                    failure(FailureKind.TRANSPORT, "Plaid response was interrupted"),
                    Duration.ZERO);
        return response.outcome.removed
                ? removed()
                : MutationAttempt.retry(
                        failure(
                                FailureKind.PROTOCOL,
                                "Plaid Item removal confirmation is incomplete"),
                        Duration.ZERO);
    }

    private static MutationAttempt<ItemRemoval> removed() {
        return MutationAttempt.branch("removed", new ItemRemoval(true), Receipt.empty());
    }

    private static Failure failure(FailureKind kind, String message) {
        return new Failure(kind, "plaid", "removeItem", message);
    }

    private static MutationAttempt<ItemRemoval> branch(
            String id, FailureKind kind, String message) {
        return MutationAttempt.branch(
                id, new ItemRemoval(false), Receipt.empty(), failure(kind, message));
    }
}
