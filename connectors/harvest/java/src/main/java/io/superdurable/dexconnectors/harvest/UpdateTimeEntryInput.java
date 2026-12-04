// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** Absolute fields to set on a Harvest time entry. */
public final class UpdateTimeEntryInput {
    /** ID is the positive time-entry ID. */
    public final long id;

    /** ProjectID replaces the project when supplied. */
    public final Long projectId;

    /** TaskID replaces the task when supplied. */
    public final Long taskId;

    /** SpentDate replaces the YYYY-MM-DD calendar date when supplied. */
    public final String spentDate;

    /** Hours replaces the decimal duration when supplied. */
    public final Double hours;

    /** Notes replace the text when supplied; empty clears it. */
    public final String notes;

    /** Construct the update. Null fields retain their provider values. */
    @JsonCreator
    public UpdateTimeEntryInput(
            @JsonProperty("id") long id,
            @JsonProperty("projectId") Long projectId,
            @JsonProperty("taskId") Long taskId,
            @JsonProperty("spentDate") String spentDate,
            @JsonProperty("hours") Double hours,
            @JsonProperty("notes") String notes) {
        this.id = id;
        this.projectId = projectId;
        this.taskId = taskId;
        this.spentDate = spentDate;
        this.hours = hours;
        this.notes = notes;
    }
}
