// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** GetTaskInput identifies a task by its Harvest ID. */
public final class GetTaskInput {
    /** Harvest id. */
    public final long id;

    /** Construct the Harvest GetTaskInput value. */
    @JsonCreator
    public GetTaskInput(@JsonProperty("id") long id) {
        this.id = id;
    }
}
