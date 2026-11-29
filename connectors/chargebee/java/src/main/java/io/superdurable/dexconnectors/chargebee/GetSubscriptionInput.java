// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.chargebee;

import com.fasterxml.jackson.annotation.*;

/** GetSubscription request parameters. */
public final class GetSubscriptionInput {
    /** Site-specific subscription identifier. */
    public final String subscriptionId;

    /** Construct the get subscription input. */
    @JsonCreator
    public GetSubscriptionInput(@JsonProperty("subscriptionId") String subscriptionId) {
        this.subscriptionId = subscriptionId == null ? "" : subscriptionId;
    }
}
