// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.chargebee;

import com.fasterxml.jackson.annotation.*;

/** Chargebee event summary. */
public final class EventSummary {
    /** Chargebee resource identifier. */
    public final String id;

    /** Chargebee event type. */
    public final String eventType;

    /** Event timestamp in Unix seconds. */
    public final long occurredAt;

    /** Construct the event summary. */
    @JsonCreator
    public EventSummary(
            @JsonProperty("id") String id,
            @JsonProperty("eventType") String eventType,
            @JsonProperty("occurredAt") long occurredAt) {
        this.id = id == null ? "" : id;
        this.eventType = eventType == null ? "" : eventType;
        this.occurredAt = occurredAt;
    }
}
