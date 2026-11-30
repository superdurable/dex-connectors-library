// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** GetNoteInput identifies one Close note activity. */
public final class GetNoteInput {
    /** NoteID is the Close acti_ identifier. */
    public final String noteId;

    /** Construct the GetNoteInput value. */
    @JsonCreator
    public GetNoteInput(@JsonProperty("noteId") String noteId) {
        this.noteId = noteId == null ? "" : noteId;
    }
}
