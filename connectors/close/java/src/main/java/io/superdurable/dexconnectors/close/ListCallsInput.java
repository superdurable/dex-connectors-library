// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** ListCallsInput selects a page of calls on one lead. */
public final class ListCallsInput {
    /** LeadID identifies the parent lead. */
    public final String leadId;

    /** Skip is the zero-based offset. */
    public final long skip;

    /** Limit caps calls; zero uses 100. */
    public final long limit;

    /** Construct the ListCallsInput value. */
    @JsonCreator
    public ListCallsInput(
            @JsonProperty("leadId") String leadId,
            @JsonProperty("skip") long skip,
            @JsonProperty("limit") long limit) {
        this.leadId = leadId == null ? "" : leadId;
        this.skip = skip;
        this.limit = limit;
    }
}
