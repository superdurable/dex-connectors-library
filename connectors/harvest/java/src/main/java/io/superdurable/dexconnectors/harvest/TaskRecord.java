// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** TaskRecord is a Harvest task and its project defaults. */
public final class TaskRecord {
    /** ID is assigned by Harvest. */
    public final long id;

    /** Name is the task label. */
    public final String name;

    /** BillableByDefault is the default billable state. */
    public final boolean billableByDefault;

    /** DefaultHourlyRate is the rate in the account currency. */
    public final double defaultHourlyRate;

    /** IsDefault controls automatic assignment to new projects. */
    public final boolean isDefault;

    /** IsActive reports whether the task is active. */
    public final boolean isActive;

    /** Construct the Harvest TaskRecord value. */
    @JsonCreator
    public TaskRecord(
            @JsonProperty("id") long id,
            @JsonProperty("name") String name,
            @JsonProperty("billableByDefault") boolean billableByDefault,
            @JsonProperty("defaultHourlyRate") double defaultHourlyRate,
            @JsonProperty("isDefault") boolean isDefault,
            @JsonProperty("isActive") boolean isActive) {
        this.id = id;
        this.name = name == null ? "" : name;
        this.billableByDefault = billableByDefault;
        this.defaultHourlyRate = defaultHourlyRate;
        this.isDefault = isDefault;
        this.isActive = isActive;
    }
}
