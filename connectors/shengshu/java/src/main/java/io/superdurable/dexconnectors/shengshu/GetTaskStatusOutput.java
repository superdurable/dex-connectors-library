// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.shengshu;

import com.fasterxml.jackson.annotation.*;

/** Public task metadata returned by Vidu. */
public final class GetTaskStatusOutput {
    /** Requested generation task identifier. */
    public final String taskId;

    /** Current video generation state. */
    public final String state;

    /** Provider failure code, or empty. */
    public final String errorCode;

    /** Credits consumed by the task. */
    public final long credits;

    /** Produced media identifiers in provider order. */
    public final java.util.List<String> creationIds;

    /** Construct the returned task metadata. */
    @JsonCreator
    public GetTaskStatusOutput(
            @JsonProperty("taskId") String taskId,
            @JsonProperty("state") String state,
            @JsonProperty("errorCode") String errorCode,
            @JsonProperty("credits") long credits,
            @JsonProperty("creationIds") java.util.List<String> creationIds) {
        this.taskId = taskId;
        this.state = state;
        this.errorCode = errorCode;
        this.credits = credits;
        this.creationIds = creationIds;
    }
}
