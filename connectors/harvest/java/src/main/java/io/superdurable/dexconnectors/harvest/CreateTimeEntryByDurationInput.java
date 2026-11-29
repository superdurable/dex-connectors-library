// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** Fields for the Harvest creation request. */
public final class CreateTimeEntryByDurationInput {
    /** Identifies the project. */
    public final long projectId;

    /** Identifies a task assigned to that project. */
    public final long taskId;

    /** ISO calendar date YYYY-MM-DD. */
    public final String spentDate;

    /** Duration of the completed entry in positive decimal hours. */
    public final double hours;

    /** Optional text attached to the entry. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String notes;

    /** Construct the CreateTimeEntryByDurationInput value. */
    @JsonCreator
    public CreateTimeEntryByDurationInput(
            @JsonProperty("projectId") long projectId,
            @JsonProperty("taskId") long taskId,
            @JsonProperty("spentDate") String spentDate,
            @JsonProperty("hours") double hours,
            @JsonProperty("notes") String notes) {
        this.projectId = projectId;
        this.taskId = taskId;
        this.spentDate = spentDate == null ? "" : spentDate;
        this.hours = hours;
        this.notes = notes == null ? "" : notes;
    }
}
