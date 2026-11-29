// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** GetExpenseInput identifies an expense by Harvest ID. */
public final class GetExpenseInput {
    /** Harvest id. */
    public final long id;

    /** Construct the Harvest GetExpenseInput value. */
    @JsonCreator
    public GetExpenseInput(@JsonProperty("id") long id) {
        this.id = id;
    }
}
