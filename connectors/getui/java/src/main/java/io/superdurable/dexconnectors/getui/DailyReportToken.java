// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.getui;

import java.time.Instant;

final class DailyReportToken {
    final String value;
    private final Instant expiresAt;

    DailyReportToken(String value, Instant expiresAt) {
        this.value = value;
        this.expiresAt = expiresAt;
    }

    boolean validAt(Instant now) {
        return now.plusSeconds(60).isBefore(expiresAt);
    }
}
