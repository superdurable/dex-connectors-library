// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.chargebee;

import com.fasterxml.jackson.annotation.*;

import java.util.List;

/** One page of subscription metadata. */
public final class SubscriptionPage {
    /** Returned subscription metadata in provider order. */
    public final List<SubscriptionStatus> subscriptions;

    /** Token for the next page, omitted on the final page. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String nextOffset;

    /** Construct the subscription page. */
    @JsonCreator
    public SubscriptionPage(
            @JsonProperty("subscriptions") List<SubscriptionStatus> subscriptions,
            @JsonProperty("nextOffset") String nextOffset) {
        this.subscriptions =
                java.util.Collections.unmodifiableList(new java.util.ArrayList<>(subscriptions));
        this.nextOffset = nextOffset == null ? "" : nextOffset;
    }
}
