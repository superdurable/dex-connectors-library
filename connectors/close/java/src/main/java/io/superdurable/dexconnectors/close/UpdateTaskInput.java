// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** UpdateTaskInput replaces selected task fields. */
@JsonInclude(JsonInclude.Include.NON_NULL)
public final class UpdateTaskInput {

    /** TaskID identifies the task to change. */
    public final String taskId;

    /** Text replaces the task description when present. */
    public final String text;

    /** IsComplete replaces the completion state when present. */
    public final Boolean isComplete;

    /** Date replaces the due date when present as YYYY-MM-DD. */
    public final String date;

    /** AssignedTo replaces the assignee with a Close user ID when present. */
    public final String assignedTo;

    /** Construct the UpdateTaskInput value. */
    @JsonCreator
    public UpdateTaskInput(
            @JsonProperty("taskId") String taskId,
            @JsonProperty("text") String text,
            @JsonProperty("isComplete") Boolean isComplete,
            @JsonProperty("date") String date,
            @JsonProperty("assignedTo") String assignedTo) {
        this.taskId = taskId == null ? "" : taskId;
        this.text = text;
        this.isComplete = isComplete;
        this.date = date;
        this.assignedTo = assignedTo;
    }
}
