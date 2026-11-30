// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** ListNotesInput selects a page of notes on one lead. */
public final class ListNotesInput {
    /** LeadID identifies the parent lead. */
    public final String leadId;

    /** Skip is the zero-based offset. */
    public final long skip;

    /** Limit caps notes; zero uses 100. */
    public final long limit;

    /** Construct the ListNotesInput value. */
    @JsonCreator
    public ListNotesInput(
            @JsonProperty("leadId") String leadId,
            @JsonProperty("skip") long skip,
            @JsonProperty("limit") long limit) {
        this.leadId = leadId == null ? "" : leadId;
        this.skip = skip;
        this.limit = limit;
    }
}
