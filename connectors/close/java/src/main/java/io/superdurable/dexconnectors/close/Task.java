// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** Task identifies a Close lead task and its completion state. */
public final class Task {
    /** ID is the provider-assigned task identifier. */
    public final String id;

    /** LeadID identifies the parent lead. */
    public final String leadId;

    /** Text is the task's description. */
    public final String text;

    /** IsComplete reports whether the task has been completed. */
    public final boolean isComplete;

    /** Construct the Task value. */
    @JsonCreator
    public Task(
            @JsonProperty("id") String id,
            @JsonProperty("leadId") String leadId,
            @JsonProperty("text") String text,
            @JsonProperty("isComplete") boolean isComplete) {
        this.id = id == null ? "" : id;
        this.leadId = leadId == null ? "" : leadId;
        this.text = text == null ? "" : text;
        this.isComplete = isComplete;
    }
}
