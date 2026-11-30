// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** Note identifies a plaintext Close note activity on a lead. */
public final class Note {
    /** ID is the provider-assigned activity identifier. */
    public final String id;

    /** LeadID identifies the parent lead. */
    public final String leadId;

    /** Note contains the plaintext body. */
    public final String note;

    /** Title is the optional note title. */
    public final String title;

    /** Pinned reports whether the note is pinned. */
    public final boolean pinned;

    /** Construct the Note value. */
    @JsonCreator
    public Note(
            @JsonProperty("id") String id,
            @JsonProperty("leadId") String leadId,
            @JsonProperty("note") String note,
            @JsonProperty("title") String title,
            @JsonProperty("pinned") boolean pinned) {
        this.id = id == null ? "" : id;
        this.leadId = leadId == null ? "" : leadId;
        this.note = note == null ? "" : note;
        this.title = title == null ? "" : title;
        this.pinned = pinned;
    }
}
