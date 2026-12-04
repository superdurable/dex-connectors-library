// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** Fields for the Harvest creation request. */
public final class CreateTaskInput {
    /** Task label. */
    public final String name;

    /** Sets the billable state for new projects. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Boolean billableByDefault;

    /** Sets a nonnegative rate in the account currency. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Double defaultHourlyRate;

    /** Adds this task to new projects. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Boolean isDefault;

    /** Selects active or archived state. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Boolean isActive;

    /** Construct the CreateTaskInput value. */
    @JsonCreator
    public CreateTaskInput(
            @JsonProperty("name") String name,
            @JsonProperty("billableByDefault") Boolean billableByDefault,
            @JsonProperty("defaultHourlyRate") Double defaultHourlyRate,
            @JsonProperty("isDefault") Boolean isDefault,
            @JsonProperty("isActive") Boolean isActive) {
        this.name = name == null ? "" : name;
        this.billableByDefault = billableByDefault;
        this.defaultHourlyRate = defaultHourlyRate;
        this.isDefault = isDefault;
        this.isActive = isActive;
    }
}
