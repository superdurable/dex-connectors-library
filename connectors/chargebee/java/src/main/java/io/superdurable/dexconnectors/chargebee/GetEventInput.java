// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.chargebee;

import com.fasterxml.jackson.annotation.*;

/** GetEvent request parameters. */
public final class GetEventInput {
    /** Site-specific event identifier. */
    public final String eventId;

    /** Construct the get event input. */
    @JsonCreator
    public GetEventInput(@JsonProperty("eventId") String eventId) {
        this.eventId = eventId == null ? "" : eventId;
    }
}
