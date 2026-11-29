// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.chargebee;

import com.fasterxml.jackson.annotation.*;

import java.util.List;

/** One page of event metadata. */
public final class EventPage {
    /** Returned event metadata in provider order. */
    public final List<EventSummary> events;

    /** Token for the next page, omitted on the final page. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String nextOffset;

    /** Construct the event page. */
    @JsonCreator
    public EventPage(
            @JsonProperty("events") List<EventSummary> events,
            @JsonProperty("nextOffset") String nextOffset) {
        this.events = java.util.Collections.unmodifiableList(new java.util.ArrayList<>(events));
        this.nextOffset = nextOffset == null ? "" : nextOffset;
    }
}
