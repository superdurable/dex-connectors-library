// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kunlun;

import com.fasterxml.jackson.annotation.*;

/** Public task metadata returned by Mureka. */
public final class GetTaskStatusOutput {
    /** Requested generation task identifier. */
    public final String taskId;

    /** Current song generation status. */
    public final String status;

    /** Generation model reported by Mureka. */
    public final String model;

    /** Construct the returned task metadata. */
    @JsonCreator
    public GetTaskStatusOutput(
            @JsonProperty("taskId") String taskId,
            @JsonProperty("status") String status,
            @JsonProperty("model") String model) {
        this.taskId = taskId;
        this.status = status;
        this.model = model;
    }
}
