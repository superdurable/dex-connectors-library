// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** TimeEntryProject in the Harvest connector contract. */
public final class TimeEntryProject {
    /** ID is the provider-assigned resource identity. */
    public final long id;

    /** Construct the Harvest TimeEntryProject value. */
    @JsonCreator
    public TimeEntryProject(@JsonProperty("id") long id) {
        this.id = id;
    }
}
