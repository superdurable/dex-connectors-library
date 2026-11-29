// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.heap;

import com.fasterxml.jackson.annotation.*;

/** Heap acceptance of the trackEvent request. */
public final class EventTracked {
    /** True when Heap acknowledged the write. */
    public final boolean accepted;

    /** Construct the typed Heap result. */
    @JsonCreator
    public EventTracked(@JsonProperty("accepted") boolean accepted) {
        this.accepted = accepted;
    }
}
