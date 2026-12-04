// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zego;

import com.fasterxml.jackson.annotation.*;

/** Current ZIM room member count reported by Zego. */
public final class GetRoomUserCountOutput {
    /** Number of current room members. */
    public final long count;

    /** Restore the reported member count from Dex. */
    @JsonCreator
    public GetRoomUserCountOutput(@JsonProperty("count") long count) {
        this.count = count;
    }
}
