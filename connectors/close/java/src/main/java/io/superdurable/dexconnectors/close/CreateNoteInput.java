// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** CreateNoteInput supplies a plaintext note on an existing lead. */
@JsonInclude(JsonInclude.Include.NON_NULL)
public final class CreateNoteInput {
    /** LeadID identifies the parent lead. */
    public final String leadId;

    /** Note is the nonempty plaintext body. */
    public final String note;

    /** Title is an optional display title. */
    public final String title;

    /** Pinned creates a pinned note when true. */
    public final Boolean pinned;

    /** Construct the CreateNoteInput value. */
    @JsonCreator
    public CreateNoteInput(
            @JsonProperty("leadId") String leadId,
            @JsonProperty("note") String note,
            @JsonProperty("title") String title,
            @JsonProperty("pinned") Boolean pinned) {
        this.leadId = leadId == null ? "" : leadId;
        this.note = note == null ? "" : note;
        this.title = title;
        this.pinned = pinned;
    }
}
