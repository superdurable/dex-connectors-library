// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** ListEmailsInput selects a page of emails on one lead. */
public final class ListEmailsInput {
    /** LeadID identifies the parent lead. */
    public final String leadId;

    /** Skip is the zero-based offset. */
    public final long skip;

    /** Limit caps emails; zero uses 100. */
    public final long limit;

    /** Construct the ListEmailsInput value. */
    @JsonCreator
    public ListEmailsInput(
            @JsonProperty("leadId") String leadId,
            @JsonProperty("skip") long skip,
            @JsonProperty("limit") long limit) {
        this.leadId = leadId == null ? "" : leadId;
        this.skip = skip;
        this.limit = limit;
    }
}
