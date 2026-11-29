// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** GetContactInput identifies a Harvest contact. */
public final class GetContactInput {
    /** Harvest id. */
    public final long id;

    /** Construct the Harvest GetContactInput value. */
    @JsonCreator
    public GetContactInput(@JsonProperty("id") long id) {
        this.id = id;
    }
}
