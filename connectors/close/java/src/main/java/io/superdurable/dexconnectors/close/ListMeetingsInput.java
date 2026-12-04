// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** ListMeetingsInput selects a page of meetings on one lead. */
public final class ListMeetingsInput {
    /** LeadID identifies the parent lead. */
    public final String leadId;

    /** Skip is the zero-based offset. */
    public final long skip;

    /** Limit caps meetings; zero uses 100. */
    public final long limit;

    /** Construct the ListMeetingsInput value. */
    @JsonCreator
    public ListMeetingsInput(
            @JsonProperty("leadId") String leadId,
            @JsonProperty("skip") long skip,
            @JsonProperty("limit") long limit) {
        this.leadId = leadId == null ? "" : leadId;
        this.skip = skip;
        this.limit = limit;
    }
}
