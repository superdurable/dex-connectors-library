// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** One bounded page of Confluence search results. */
public final class SearchPagesInput {
    /** Typed filters for this CQL search. */
    public final PageSearchFilter filter;
    /** Page size from 1 to 100. Zero selects 25. */
    public final int pageSize;
    /** Continuation cursor. Blank starts a fresh search. */
    public final String cursor;

    /** Construct this value from its wire fields. */
    @JsonCreator
    public SearchPagesInput(
            @JsonProperty("filter") PageSearchFilter filter,
            @JsonProperty("pageSize") int pageSize,
            @JsonProperty("cursor") String cursor) {
        this.filter = filter == null ? new PageSearchFilter(null, null, null, null, null, null) : filter;
        this.pageSize = pageSize;
        this.cursor = cursor == null ? "" : cursor;
    }
}
