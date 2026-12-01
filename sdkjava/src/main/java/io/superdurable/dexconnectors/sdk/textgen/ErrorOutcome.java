// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sdk.textgen;

import io.superdurable.dexconnectors.sdk.FailureKind;

import java.util.Objects;

/** Shared classification of a text-generation provider error before returning a Query attempt. */
public final class ErrorOutcome {
    /** Disposition for a definite rejection, policy block, protocol error or transient failure. */
    public enum Disposition {
        /** Repeat under the Step retry policy. */
        RETRY,
        /** Select providerRejected. */
        PROVIDER_REJECTED,
        /** Select blocked with a content-policy finish reason. */
        BLOCKED,
        /** Select invalidResponse. */
        INVALID_RESPONSE
    }

    /** Disposition selected by the wire format or the HTTP default rules. */
    public final Disposition disposition;

    /** Failure kind reported by the Query attempt. */
    public final FailureKind kind;

    /**
     * Create the result of a provider error rule.
     *
     * @param disposition retry or branch decision
     * @param kind corresponding failure classification
     */
    public ErrorOutcome(Disposition disposition, FailureKind kind) {
        this.disposition = Objects.requireNonNull(disposition);
        this.kind = Objects.requireNonNull(kind);
    }

    /**
     * Classify a non-success HTTP status after all dialect-specific rules.
     *
     * @param status HTTP status code
     * @return retry or terminal branch classification
     */
    public static ErrorOutcome fromHttpStatus(int status) {
        if (status == 429) return new ErrorOutcome(Disposition.RETRY, FailureKind.RATE_LIMIT);
        if (status == 408 || status >= 500 && status != 501)
            return new ErrorOutcome(Disposition.RETRY, FailureKind.AVAILABILITY);
        if (status >= 300 && status < 400)
            return new ErrorOutcome(Disposition.INVALID_RESPONSE, FailureKind.PROTOCOL);
        FailureKind kind;
        switch (status) {
            case 401:
                kind = FailureKind.AUTHENTICATION;
                break;
            case 402:
                kind = FailureKind.QUOTA_EXHAUSTED;
                break;
            case 403:
                kind = FailureKind.AUTHORIZATION;
                break;
            case 404:
                kind = FailureKind.NOT_FOUND;
                break;
            case 409:
                kind = FailureKind.CONFLICT;
                break;
            default:
                kind = FailureKind.PROVIDER_REJECTION;
        }
        return new ErrorOutcome(Disposition.PROVIDER_REJECTED, kind);
    }
}
