// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mailgun;

import com.fasterxml.jackson.annotation.*;

/** Select one page of sending domains. */
public final class ListDomainsInput {
    /** Zero-based page offset. */
    public final long skip;

    /** Page size up to 1000. Zero uses Mailgun’s default. */
    public final long limit;

    /** Construct the ListDomainsInput value. */
    @JsonCreator
    public ListDomainsInput(@JsonProperty("skip") long skip, @JsonProperty("limit") long limit) {
        this.skip = skip;
        this.limit = limit;
    }
}
