// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mailgun;

import com.fasterxml.jackson.annotation.*;

import java.util.List;

/** A page of Mailgun delivery events. */
public final class EventsOutput {
    /** Returned events in provider order. */
    public final List<Event> events;

    /** Construct the EventsOutput value. */
    @JsonCreator
    public EventsOutput(@JsonProperty("events") List<Event> events) {
        this.events = events;
    }
}
