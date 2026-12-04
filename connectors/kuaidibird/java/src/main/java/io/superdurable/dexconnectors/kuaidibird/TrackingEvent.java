// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kuaidibird;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** A projected tracking event. */
public final class TrackingEvent {
    /** Time is the event timestamp string returned by KuaidiBird. */
    public final String time;

    /**
     * Content is the carrier's event description; carriers may include contact details in this
     * text.
     */
    public final String content;

    /** Construct the TrackingEvent wire value. */
    @JsonCreator
    public TrackingEvent(
            @JsonProperty("time") String time, @JsonProperty("content") String content) {
        this.time = time == null ? "" : time;
        this.content = content == null ? "" : content;
    }
}
