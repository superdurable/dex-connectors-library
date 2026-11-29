// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** GetTimeEntryInput identifies one Harvest time entry. */
public final class GetTimeEntryInput {
    /** ID is the positive time-entry ID. */
    public final long id;

    /** Construct the Harvest GetTimeEntryInput value. */
    @JsonCreator
    public GetTimeEntryInput(@JsonProperty("id") long id) {
        this.id = id;
    }
}
