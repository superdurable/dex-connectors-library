// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** ListContactsInput selects a page under one lead. */
public final class ListContactsInput {
    /** LeadID is the parent lead identifier. */
    public final String leadId;

    /** Skip is the zero-based offset. */
    public final long skip;

    /** Limit caps returned contacts; zero uses 100. */
    public final long limit;

    /** Construct the ListContactsInput value. */
    @JsonCreator
    public ListContactsInput(
            @JsonProperty("leadId") String leadId,
            @JsonProperty("skip") long skip,
            @JsonProperty("limit") long limit) {
        this.leadId = leadId == null ? "" : leadId;
        this.skip = skip;
        this.limit = limit;
    }
}
