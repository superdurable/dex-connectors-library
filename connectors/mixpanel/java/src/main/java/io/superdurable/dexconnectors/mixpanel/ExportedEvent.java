// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mixpanel;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** ExportedEvent contains only non-secret identity fields from one raw event. */
public final class ExportedEvent {
    /** Event is the event name. */
    public final String event;

    /** DistinctID identifies the user. */
    public final String distinctID;

    /** Time is the Unix event timestamp in seconds. */
    public final long time;

    /** InsertID is the provider's deduplication ID. */
    public final String insertID;

    /** Construct the ExportedEvent wire value. */
    @JsonCreator
    public ExportedEvent(
            @JsonProperty("event") String event,
            @JsonProperty("distinctID") String distinctID,
            @JsonProperty("time") long time,
            @JsonProperty("insertID") String insertID) {
        this.event = event == null ? "" : event;
        this.distinctID = distinctID == null ? "" : distinctID;
        this.time = time;
        this.insertID = insertID == null ? "" : insertID;
    }
}
