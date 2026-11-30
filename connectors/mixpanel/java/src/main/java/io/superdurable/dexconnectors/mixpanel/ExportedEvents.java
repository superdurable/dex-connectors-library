// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mixpanel;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** ExportedEvents is a bounded raw event batch; raw exports can include duplicates. */
public final class ExportedEvents {
    /** Events contains at most the requested limit, without arbitrary properties. */
    public final List<ExportedEvent> events;

    /** Construct the ExportedEvents wire value. */
    @JsonCreator
    public ExportedEvents(@JsonProperty("events") List<ExportedEvent> events) {
        this.events = events == null ? Collections.emptyList() : events;
    }
}
