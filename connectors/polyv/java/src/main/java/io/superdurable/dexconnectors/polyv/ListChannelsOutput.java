// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.polyv;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Live channel IDs in provider order. */
public final class ListChannelsOutput {
    /** Decimal channel IDs, including any leading zeroes. */
    public final List<String> channelIds;

    /** Construct the value used by Dex. */
    @JsonCreator
    public ListChannelsOutput(@JsonProperty("channelIds") List<String> channelIds) {
        this.channelIds = Collections.unmodifiableList(new ArrayList<>(channelIds));
    }
}
