// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.shengshu;

import com.fasterxml.jackson.annotation.*;

/** Input to the getTaskStatus query. */
public final class GetTaskStatusInput {
    /** Identifier returned by task creation. */
    public final String taskId;

    /** Construct the GetTaskStatusInput wire value. */
    @JsonCreator
    public GetTaskStatusInput(@JsonProperty("taskId") String taskId) {
        this.taskId = taskId == null ? "" : taskId;
    }
}
