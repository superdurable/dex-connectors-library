// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.dedao;

import com.fasterxml.jackson.annotation.*;

/** State of an asynchronous Get Note save operation. */
public final class GetNoteTaskStatusOutput {
    /** Task ID supplied by the caller. */
    public final String taskID;

    /** Current pending, processing, success, or failed state. */
    public final String status;

    /** Resulting note ID, or empty when the provider omits it. */
    public final String noteID;

    /** Restore task metadata from its Dex representation. */
    @JsonCreator
    public GetNoteTaskStatusOutput(
            @JsonProperty("taskID") String taskID,
            @JsonProperty("status") String status,
            @JsonProperty("noteID") String noteID) {
        this.taskID = taskID;
        this.status = status;
        this.noteID = noteID;
    }
}
