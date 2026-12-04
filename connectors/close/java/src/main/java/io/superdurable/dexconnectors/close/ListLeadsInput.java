// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** ListLeadsInput selects one Close lead page. */
public final class ListLeadsInput {
    /** Skip is the zero-based offset into the lead list. */
    public final long skip;

    /** Limit caps leads returned; zero uses 100. */
    public final long limit;

    /** Construct the ListLeadsInput value. */
    @JsonCreator
    public ListLeadsInput(@JsonProperty("skip") long skip, @JsonProperty("limit") long limit) {
        this.skip = skip;
        this.limit = limit;
    }
}
