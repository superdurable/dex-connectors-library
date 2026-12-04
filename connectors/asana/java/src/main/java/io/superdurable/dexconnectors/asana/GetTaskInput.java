// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import com.fasterxml.jackson.annotation.*;

/** GetTaskInput identifies one task. */
public final class GetTaskInput {
    /** TaskID is the task's gid, the number in its Asana URL, such as 1204567890123456. */
    @JsonProperty("taskId")
    public final String taskId;

    /** Construct GetTaskInput from its wire fields. */
    @JsonCreator
    public GetTaskInput(@JsonProperty("taskId") String taskId) {
        this.taskId = taskId == null ? "" : taskId;
    }
}
