// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.heap;

import com.fasterxml.jackson.annotation.*;

/** Heap acceptance of the setUserProperties request. */
public final class UserPropertiesResult {
    /** True when Heap acknowledged the write. */
    public final boolean accepted;

    /** Construct the typed Heap result. */
    @JsonCreator
    public UserPropertiesResult(@JsonProperty("accepted") boolean accepted) {
        this.accepted = accepted;
    }
}
