// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.heap;

import com.fasterxml.jackson.annotation.*;

import java.util.Map;

/** Record a deduplicated event for one Heap user. */
public final class TrackEventInput {
    /** Permanent user identity in this Heap environment. */
    public final String identity;

    /** Custom Heap event name. */
    public final String event;

    /** RFC3339 event time. Empty uses ingestion time. */
    public final String timestamp;

    /** Non-secret string properties to send to Heap. */
    public final Map<String, String> properties;

    /** Construct the typed Heap request. */
    @JsonCreator
    public TrackEventInput(
            @JsonProperty("identity") String identity,
            @JsonProperty("event") String event,
            @JsonProperty("timestamp") String timestamp,
            @JsonProperty("properties") Map<String, String> properties) {
        this.identity = identity == null ? "" : identity;
        this.event = event == null ? "" : event;
        this.timestamp = timestamp == null ? "" : timestamp;
        this.properties = properties;
    }
}
