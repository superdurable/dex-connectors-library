// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** GetProjectInput identifies one Harvest project. */
public final class GetProjectInput {
    /** ID is the positive Harvest project ID. */
    public final long id;

    /** Construct the Harvest GetProjectInput value. */
    @JsonCreator
    public GetProjectInput(@JsonProperty("id") long id) {
        this.id = id;
    }
}
