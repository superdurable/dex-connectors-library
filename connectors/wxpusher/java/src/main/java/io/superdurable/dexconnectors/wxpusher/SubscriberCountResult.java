// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.wxpusher;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Subscription count returned by WxPusher. */
public final class SubscriberCountResult {
    /** Number of subscription records. One user can hold multiple subscriptions. */
    public final long total;

    /** Restore the aggregate counts from a Dex result. */
    @JsonCreator
    public SubscriberCountResult(@JsonProperty("total") long total) {
        this.total = total;
    }
}
