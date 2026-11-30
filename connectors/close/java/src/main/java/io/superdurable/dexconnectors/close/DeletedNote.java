// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** DeletedNote confirms that a note is absent. */
public final class DeletedNote {
    /** NoteID identifies the absent note. */
    public final String noteId;

    /** Construct the DeletedNote value. */
    @JsonCreator
    public DeletedNote(@JsonProperty("noteId") String noteId) {
        this.noteId = noteId == null ? "" : noteId;
    }
}
