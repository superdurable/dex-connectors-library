// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mailgun;

import com.fasterxml.jackson.annotation.*;

/** One delivery event. */
public final class Event {
    /** Provider event identity. */
    public final String id;

    /** Provider event type. */
    public final String event;

    /** Epoch seconds including fractional seconds. */
    public final double timestamp;

    /** Construct the Event value. */
    @JsonCreator
    public Event(
            @JsonProperty("id") String id,
            @JsonProperty("event") String event,
            @JsonProperty("timestamp") double timestamp) {
        this.id = id == null ? "" : id;
        this.event = event == null ? "" : event;
        this.timestamp = timestamp;
    }
}
