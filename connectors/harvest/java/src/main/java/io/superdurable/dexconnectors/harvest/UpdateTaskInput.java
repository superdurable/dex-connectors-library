// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** Absolute fields to set on a Harvest task. */
public final class UpdateTaskInput {
    /** ID is the positive Harvest task ID. */
    public final long id;

    /** Name replaces the task label when supplied. */
    public final String name;

    /** BillableByDefault replaces the default billable state. */
    public final Boolean billableByDefault;

    /** DefaultHourlyRate replaces the nonnegative rate in the account currency. */
    public final Double defaultHourlyRate;

    /** IsDefault replaces the automatic assignment setting. */
    public final Boolean isDefault;

    /** IsActive archives or restores the task. */
    public final Boolean isActive;

    /** Construct the update. Null fields retain their provider values. */
    @JsonCreator
    public UpdateTaskInput(
            @JsonProperty("id") long id,
            @JsonProperty("name") String name,
            @JsonProperty("billableByDefault") Boolean billableByDefault,
            @JsonProperty("defaultHourlyRate") Double defaultHourlyRate,
            @JsonProperty("isDefault") Boolean isDefault,
            @JsonProperty("isActive") Boolean isActive) {
        this.id = id;
        this.name = name;
        this.billableByDefault = billableByDefault;
        this.defaultHourlyRate = defaultHourlyRate;
        this.isDefault = isDefault;
        this.isActive = isActive;
    }
}
