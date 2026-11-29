// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** Fields for the Harvest creation request. */
public final class CreateTimeEntryByStartEndInput {
    /** Identifies the project. */
    public final long projectId;

    /** Identifies a task assigned to that project. */
    public final long taskId;

    /** ISO calendar date YYYY-MM-DD. */
    public final String spentDate;

    /** Local 24-hour HH:MM time. */
    public final String startedTime;

    /** Local end time in 24-hour HH:MM format, after the start time. */
    public final String endedTime;

    /** Optional text attached to the entry. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String notes;

    /** Construct the CreateTimeEntryByStartEndInput value. */
    @JsonCreator
    public CreateTimeEntryByStartEndInput(
            @JsonProperty("projectId") long projectId,
            @JsonProperty("taskId") long taskId,
            @JsonProperty("spentDate") String spentDate,
            @JsonProperty("startedTime") String startedTime,
            @JsonProperty("endedTime") String endedTime,
            @JsonProperty("notes") String notes) {
        this.projectId = projectId;
        this.taskId = taskId;
        this.spentDate = spentDate == null ? "" : spentDate;
        this.startedTime = startedTime == null ? "" : startedTime;
        this.endedTime = endedTime == null ? "" : endedTime;
        this.notes = notes == null ? "" : notes;
    }
}
