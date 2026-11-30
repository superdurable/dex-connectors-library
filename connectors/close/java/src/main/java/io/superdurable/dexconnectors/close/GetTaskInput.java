// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** GetTaskInput identifies a single Close task. */
public final class GetTaskInput {
    /** TaskID is the Close task_ identifier. */
    public final String taskId;

    /** Construct the GetTaskInput value. */
    @JsonCreator
    public GetTaskInput(@JsonProperty("taskId") String taskId) {
        this.taskId = taskId == null ? "" : taskId;
    }
}
