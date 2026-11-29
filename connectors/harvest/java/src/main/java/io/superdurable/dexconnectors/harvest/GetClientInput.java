// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** GetClientInput identifies a client by its positive Harvest ID. */
public final class GetClientInput {
    /** ID is the client ID in Harvest. */
    public final long id;

    /** Construct the Harvest GetClientInput value. */
    @JsonCreator
    public GetClientInput(@JsonProperty("id") long id) {
        this.id = id;
    }
}
