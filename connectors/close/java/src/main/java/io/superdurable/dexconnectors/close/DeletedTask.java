// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** DeletedTask confirms that a task is absent. */
public final class DeletedTask {
    /** TaskID identifies the absent task. */
    public final String taskId;

    /** Construct the DeletedTask value. */
    @JsonCreator
    public DeletedTask(@JsonProperty("taskId") String taskId) {
        this.taskId = taskId == null ? "" : taskId;
    }
}
