// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mixpanel;

import io.superdurable.dexconnectors.sdk.*;

import java.time.Duration;

final class DispatchFailure extends Exception {
    final FailureKind kind;
    final Duration delay;
    final int refusal;

    DispatchFailure(FailureKind kind, String message) {
        this(kind, message, Duration.ZERO, 0);
    }

    DispatchFailure(FailureKind kind, String message, Duration delay, int refusal) {
        super(message);
        this.kind = kind;
        this.delay = delay;
        this.refusal = refusal;
    }

    Failure failure(String op) {
        return new Failure(kind, "mixpanel", op, getMessage());
    }

    <O> QueryAttempt<O> query(String op, O empty) {
        String branch;
        if (refusal != 0) branch = "providerRejected";
        else if (kind == FailureKind.AUTHENTICATION || kind == FailureKind.VALIDATION)
            branch = "defect";
        else if (kind == FailureKind.RESPONSE_TOO_LARGE || kind == FailureKind.PROTOCOL)
            branch = "invalidResponse";
        else return QueryAttempt.retry(failure(op), delay);
        return QueryAttempt.branch(branch, empty, Receipt.empty(), failure(op));
    }
}
