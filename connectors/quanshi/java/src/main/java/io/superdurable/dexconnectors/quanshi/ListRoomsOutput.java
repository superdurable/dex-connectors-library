// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.quanshi;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Rooms accessible to the administrator returned by the token exchange. */
public final class ListRoomsOutput {
    /** Rooms in the order returned by Quanshi. */
    public final List<RoomSummary> rooms;

    /** Bind the room summaries returned by the query. */
    @JsonCreator
    public ListRoomsOutput(@JsonProperty("rooms") List<RoomSummary> rooms) {
        this.rooms = Objects.requireNonNull(rooms);
    }
}
