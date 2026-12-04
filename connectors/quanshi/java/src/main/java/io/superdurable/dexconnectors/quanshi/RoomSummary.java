// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.quanshi;

import com.fasterxml.jackson.annotation.*;

/** Public metadata for one room accessible to the Quanshi API user. */
public final class RoomSummary {
    /** Stable provider room identifier. */
    public final long id;

    /** Meeting room name. */
    public final String name;

    /** Number of people the room supports. */
    public final long capacity;

    /** Provider roomStatus value. */
    public final long status;

    /** Construct the room metadata returned by Quanshi. */
    @JsonCreator
    public RoomSummary(
            @JsonProperty("id") long id,
            @JsonProperty("name") String name,
            @JsonProperty("capacity") long capacity,
            @JsonProperty("status") long status) {
        this.id = id;
        this.name = name;
        this.capacity = capacity;
        this.status = status;
    }
}
