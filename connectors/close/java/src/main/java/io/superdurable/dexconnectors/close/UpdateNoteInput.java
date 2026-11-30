// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** UpdateNoteInput replaces selected note fields. */
@JsonInclude(JsonInclude.Include.NON_NULL)
public final class UpdateNoteInput {

    /** NoteID identifies the note to change. */
    public final String noteId;

    /** Note replaces the plaintext body when present. */
    public final String note;

    /** Title replaces the title when present; empty clears it. */
    public final String title;

    /** Pinned replaces the pinned state when present. */
    public final Boolean pinned;

    /** Construct the UpdateNoteInput value. */
    @JsonCreator
    public UpdateNoteInput(
            @JsonProperty("noteId") String noteId,
            @JsonProperty("note") String note,
            @JsonProperty("title") String title,
            @JsonProperty("pinned") Boolean pinned) {
        this.noteId = noteId == null ? "" : noteId;
        this.note = note;
        this.title = title;
        this.pinned = pinned;
    }
}
