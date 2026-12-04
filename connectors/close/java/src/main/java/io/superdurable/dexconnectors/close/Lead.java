// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** Lead identifies a Close lead and its display name. */
public final class Lead {
    /** ID is the provider-assigned resource identity. */
    public final String id;

    /** Name is the resource display name. */
    public final String name;

    /** Construct the Lead value. */
    @JsonCreator
    public Lead(@JsonProperty("id") String id, @JsonProperty("name") String name) {
        this.id = id == null ? "" : id;
        this.name = name == null ? "" : name;
    }
}
