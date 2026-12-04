// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.polyv;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Parameterless request for the Polyv channel list. */
public final class ListChannelsInput {
    /** Request the account’s channel IDs. */
    @JsonCreator
    public ListChannelsInput() {}

    /** Serialize the parameterless query as an empty JSON object. */
    @JsonValue
    public Map<String, Object> asObject() {
        return Collections.emptyMap();
    }
}
