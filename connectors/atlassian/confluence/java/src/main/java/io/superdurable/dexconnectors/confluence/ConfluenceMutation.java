// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.CallId;
import io.superdurable.dexconnectors.sdk.Failure;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.Mutation;
import io.superdurable.dexconnectors.sdk.MutationAttempt;
import io.superdurable.dexconnectors.sdk.MutationDefinition;
import io.superdurable.dexconnectors.sdk.Receipt;
import java.time.Duration;
import java.time.Instant;

abstract class ConfluenceMutation<Input, Output> implements Mutation<Input, Output> {
    private static final Duration SETTLE_DELAY = Duration.ofSeconds(5);
    final ConfluenceClient client;
    private final String operation;
    private final MutationDefinition definition;

    ConfluenceMutation(ConfluenceClient client, String operation) {
        this.client = client;
        this.operation = operation;
        this.definition = ConfluenceClient.mutationDefinition(operation);
    }

    @Override public final MutationDefinition definition() {
        return definition;
    }

    @Override public final String idempotencyKey(CallId callId, Input input) {
        return callId.value();
    }

    final Failure failure(FailureKind kind, String message) {
        return new Failure(kind, "confluence", operation, message);
    }

    final MutationAttempt<Output> defect(Output output, FailureKind kind, String reason) {
        return refused("defect", output, Receipt.empty(), kind, reason);
    }

    final MutationAttempt<Output> refused(String branch, Output output, Receipt receipt,
            FailureKind kind, String reason) {
        return MutationAttempt.branch(branch, output, receipt, failure(kind, reason));
    }

    final MutationAttempt<Output> readFailure(Output output, ConfluenceClient.ReadFailure failure) {
        return failure.isRetry() ? retry(failure.kind, failure.getMessage(), failure.delay)
                : defect(output, failure.kind, failure.getMessage());
    }

    final MutationAttempt<Output> retry(FailureKind kind, String reason, Duration delay) {
        return MutationAttempt.retry(failure(kind, reason), delay);
    }

    final MutationAttempt<Output> settle(FailureKind kind, String reason, Duration delay) {
        return retry(kind, reason, delay.compareTo(SETTLE_DELAY) < 0 ? SETTLE_DELAY : delay);
    }

    static Instant firstAttemptAt(Call call) {
        Instant now = Instant.now();
        Instant first = call.getContext() == null ? null : call.getContext().getFirstAttemptAt();
        return first != null && first.isBefore(now) ? first : now;
    }

    static void validateTitle(String title) {
        if (title.isEmpty()) throw new IllegalArgumentException("title is required");
        if (PageSearchFilter.length(title) > 255)
            throw new IllegalArgumentException("title cannot exceed 255 characters");
        if (PageSearchFilter.hasControls(title))
            throw new IllegalArgumentException("title must be one line without control characters");
    }
}
