// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** GetEstimateInput identifies an estimate by Harvest ID. */
public final class GetEstimateInput {
    /** Harvest id. */
    public final long id;

    /** Construct the Harvest GetEstimateInput value. */
    @JsonCreator
    public GetEstimateInput(@JsonProperty("id") long id) {
        this.id = id;
    }
}
