// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.chargebee;

import com.fasterxml.jackson.annotation.*;

/** Chargebee subscription status. */
public final class SubscriptionStatus {
    /** Chargebee resource identifier. */
    public final String id;

    /** Billing currency code. */
    public final String currencyCode;

    /** Status reported by the site. */
    public final String status;

    /** Construct the subscription status. */
    @JsonCreator
    public SubscriptionStatus(
            @JsonProperty("id") String id,
            @JsonProperty("currencyCode") String currencyCode,
            @JsonProperty("status") String status) {
        this.id = id == null ? "" : id;
        this.currencyCode = currencyCode == null ? "" : currencyCode;
        this.status = status == null ? "" : status;
    }
}
