// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.plaid;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.MissingNode;

import io.superdurable.dexconnectors.sdk.FailureKind;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.Duration;

final class PlaidResponse {
    final int status;
    final JsonNode fields;
    final PlaidItemOutcome outcome;
    final FailureKind error;
    final Duration delay;

    PlaidResponse(int status, byte[] body, FailureKind error, Duration delay) {
        this.status = status;
        this.error = error;
        this.delay = delay;
        JsonNode decoded = null;
        if (body != null) {
            try {
                decoded = PlaidClient.JSON.readTree(new String(body, StandardCharsets.UTF_8));
            } catch (IOException malformed) {
                decoded = null;
            }
        }
        this.outcome = decoded == null ? new PlaidItemOutcome() : PlaidItemOutcome.decode(body);
        this.fields = decoded == null ? MissingNode.getInstance() : decoded;
    }

    static PlaidResponse failed(int status, FailureKind error, Duration delay) {
        return new PlaidResponse(status, null, error, delay);
    }

    boolean shouldRetryRequest() {
        return (status == 0 && error == FailureKind.TRANSPORT)
                || status == 429
                || status == 408
                || status >= 500;
    }

    String retryMessage() {
        if (status == 429) return "Plaid rate limited the request";
        return status == 0 ? "Plaid request failed" : "Plaid is temporarily unavailable";
    }
}
