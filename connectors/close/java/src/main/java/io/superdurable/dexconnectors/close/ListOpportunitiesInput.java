// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** ListOpportunitiesInput selects a page under one lead. */
public final class ListOpportunitiesInput {
    /** LeadID identifies the parent lead. */
    public final String leadId;

    /** Skip is the zero-based offset. */
    public final long skip;

    /** Limit caps records; zero uses 100. */
    public final long limit;

    /** Construct the ListOpportunitiesInput value. */
    @JsonCreator
    public ListOpportunitiesInput(
            @JsonProperty("leadId") String leadId,
            @JsonProperty("skip") long skip,
            @JsonProperty("limit") long limit) {
        this.leadId = leadId == null ? "" : leadId;
        this.skip = skip;
        this.limit = limit;
    }
}
