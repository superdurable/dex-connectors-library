// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** SMSPage contains a bounded page of SMS activities. */
public final class SMSPage {
    /** Messages contains the returned activities. */
    public final List<SMSActivity> messages;

    /** HasMore reports whether another page exists. */
    public final boolean hasMore;

    /** Construct the SMSPage value. */
    @JsonCreator
    public SMSPage(
            @JsonProperty("messages") List<SMSActivity> messages,
            @JsonProperty("hasMore") boolean hasMore) {
        this.messages =
                messages == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(messages));
        this.hasMore = hasMore;
    }
}
