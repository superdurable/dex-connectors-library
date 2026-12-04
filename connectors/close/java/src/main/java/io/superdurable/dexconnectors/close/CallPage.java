// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** CallPage contains a bounded page of call activities. */
public final class CallPage {
    /** Calls contains the returned call activities. */
    public final List<CallActivity> calls;

    /** HasMore reports whether another page exists. */
    public final boolean hasMore;

    /** Construct the CallPage value. */
    @JsonCreator
    public CallPage(
            @JsonProperty("calls") List<CallActivity> calls,
            @JsonProperty("hasMore") boolean hasMore) {
        this.calls =
                calls == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(calls));
        this.hasMore = hasMore;
    }
}
