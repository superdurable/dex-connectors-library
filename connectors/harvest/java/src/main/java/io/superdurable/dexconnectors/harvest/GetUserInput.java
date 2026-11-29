// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** GetUserInput identifies one Harvest user. */
public final class GetUserInput {
    /** ID is the positive Harvest user ID. */
    public final long id;

    /** Construct the Harvest GetUserInput value. */
    @JsonCreator
    public GetUserInput(@JsonProperty("id") long id) {
        this.id = id;
    }
}
