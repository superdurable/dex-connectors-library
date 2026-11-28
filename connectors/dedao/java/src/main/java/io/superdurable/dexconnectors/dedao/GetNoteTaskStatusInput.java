// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.dedao;

import com.fasterxml.jackson.annotation.*;

/** Input to the getNoteTaskStatus query. */
public final class GetNoteTaskStatusInput {
    /** Task ID returned by an asynchronous note-save request. */
    public final String taskID;

    /** Construct the GetNoteTaskStatusInput wire value. */
    @JsonCreator
    public GetNoteTaskStatusInput(@JsonProperty("taskID") String taskID) {
        this.taskID = taskID == null ? "" : taskID;
    }
}
