// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.cainiao;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** A projected tracking event. */
public final class WaybillEvent {
    /** Action is the provider's event action code. */
    public final String action;

    /** Description is the provider's event description. */
    public final String description;

    /** Time is the provider's event timestamp in yyyy-MM-dd HH:mm:ss format. */
    public final String time;

    /** Construct the WaybillEvent wire value. */
    @JsonCreator
    public WaybillEvent(
            @JsonProperty("action") String action,
            @JsonProperty("description") String description,
            @JsonProperty("time") String time) {
        this.action = action == null ? "" : action;
        this.description = description == null ? "" : description;
        this.time = time == null ? "" : time;
    }
}
