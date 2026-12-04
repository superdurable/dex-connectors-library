// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import com.fasterxml.jackson.annotation.*;

/** Result of an Asana task update. */
public final class UpdateTaskOutput {
    /** GID of the requested task. */
    @JsonProperty("taskId")
    public final String taskId;

    /** Task returned after applying the changes, present on the updated branch. */
    @JsonProperty("task")
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Task task;

    /** Whether Asana confirmed the section move during the attempt. */
    @JsonProperty("isMovedToSection")
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean isMovedToSection;

    /** Construct UpdateTaskOutput from its wire fields. */
    @JsonCreator
    public UpdateTaskOutput(
            @JsonProperty("taskId") String taskId,
            @JsonProperty("task") Task task,
            @JsonProperty("isMovedToSection") boolean isMovedToSection) {
        this.taskId = taskId == null ? "" : taskId;
        this.task = task;
        this.isMovedToSection = isMovedToSection;
    }
}
