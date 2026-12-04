// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** TimeEntryActionInput identifies the Harvest timer to stop. */
public final class TimeEntryActionInput {
    /** ID is the positive time-entry ID. */
    public final long id;

    /** Construct the Harvest TimeEntryActionInput value. */
    @JsonCreator
    public TimeEntryActionInput(@JsonProperty("id") long id) {
        this.id = id;
    }
}
