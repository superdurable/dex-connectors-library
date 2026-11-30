// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** DeleteNoteInput identifies a note to remove. */
public final class DeleteNoteInput {
    /** NoteID identifies the note to remove. */
    public final String noteId;

    /** Construct the DeleteNoteInput value. */
    @JsonCreator
    public DeleteNoteInput(@JsonProperty("noteId") String noteId) {
        this.noteId = noteId == null ? "" : noteId;
    }
}
