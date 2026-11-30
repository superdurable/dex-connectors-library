// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mixpanel;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** TrackEventInput identifies one stable event across Dex retries. */
public final class TrackEventInput {
    /** Event is the Mixpanel event name. */
    public final String event;

    /** DistinctID identifies the associated user and must remain stable across retries. */
    public final String distinctID;

    /** Time is the event's Unix timestamp in seconds and must remain stable across retries. */
    public final long time;

    /** Properties contains optional non-secret string properties. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final Map<String, String> properties;

    /** Construct the TrackEventInput wire value. */
    @JsonCreator
    public TrackEventInput(
            @JsonProperty("event") String event,
            @JsonProperty("distinctID") String distinctID,
            @JsonProperty("time") long time,
            @JsonProperty("properties") Map<String, String> properties) {
        this.event = event == null ? "" : event;
        this.distinctID = distinctID == null ? "" : distinctID;
        this.time = time;
        this.properties = properties == null ? Collections.emptyMap() : properties;
    }
}
