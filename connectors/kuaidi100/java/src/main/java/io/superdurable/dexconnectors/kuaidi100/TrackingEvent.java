// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kuaidi100;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** A projected tracking event. */
public final class TrackingEvent {
    /** Time is the provider's event timestamp string. */
    public final String time;

    /** Content is the provider's parcel-status narrative. */
    public final String content;

    /** Construct the TrackingEvent wire value. */
    @JsonCreator
    public TrackingEvent(
            @JsonProperty("time") String time, @JsonProperty("content") String content) {
        this.time = time == null ? "" : time;
        this.content = content == null ? "" : content;
    }
}
