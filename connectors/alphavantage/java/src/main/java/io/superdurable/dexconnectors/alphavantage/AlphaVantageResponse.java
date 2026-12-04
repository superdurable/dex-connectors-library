// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.alphavantage;


import io.superdurable.dexconnectors.sdk.FailureKind;

import java.time.Duration;

final class AlphaVantageResponse {
    final int status;
    final byte[] body;
    final Duration delay;
    final FailureKind error;

    AlphaVantageResponse(int status, byte[] body, FailureKind error, Duration delay) {
        this.status = status;
        this.body = body;
        this.error = error;
        this.delay = delay;
    }

    static AlphaVantageResponse failed(int status, FailureKind error, Duration delay) {
        return new AlphaVantageResponse(status, null, error, delay);
    }

    boolean shouldRetryRequest() {
        return (status == 0 && error == FailureKind.AVAILABILITY)
                || status == 429
                || status == 408
                || status >= 500;
    }

    String retryMessage() {
        if (status == 429) return "AlphaVantage rate limited the request";
        return status == 0
                ? "AlphaVantage request failed"
                : "AlphaVantage is temporarily unavailable";
    }
}
