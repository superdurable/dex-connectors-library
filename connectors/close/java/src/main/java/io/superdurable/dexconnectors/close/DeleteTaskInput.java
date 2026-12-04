// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** DeleteTaskInput identifies one task to remove. */
public final class DeleteTaskInput {
    /** TaskID identifies the task to remove. */
    public final String taskId;

    /** Construct the DeleteTaskInput value. */
    @JsonCreator
    public DeleteTaskInput(@JsonProperty("taskId") String taskId) {
        this.taskId = taskId == null ? "" : taskId;
    }
}
