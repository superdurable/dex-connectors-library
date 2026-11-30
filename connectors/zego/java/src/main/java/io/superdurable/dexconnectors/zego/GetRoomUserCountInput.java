// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zego;

import com.fasterxml.jackson.annotation.*;

/** Existing ZIM room to inspect. */
public final class GetRoomUserCountInput {
    /** Zego ZIM room identifier. */
    public final String roomId;

    /** Restore the ZIM room identifier from Dex. */
    @JsonCreator
    public GetRoomUserCountInput(@JsonProperty("roomId") String roomId) {
        this.roomId = roomId;
    }
}
