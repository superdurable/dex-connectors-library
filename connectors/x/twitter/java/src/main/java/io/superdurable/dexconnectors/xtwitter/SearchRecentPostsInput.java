// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.xtwitter;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Query and pagination for recent Post search. */
public final class SearchRecentPostsInput {
    /** Search expression, up to 4096 UTF-8 bytes. */
    public final String query;

    /** Results per page, from 10 to 100. Zero uses the provider default. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long maxResults;

    /** Opaque cursor from a prior page, or empty for the first page. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String nextToken;

    /** Construct the query and pagination for recent Post search. */
    @JsonCreator
    public SearchRecentPostsInput(
            @JsonProperty("query") String query,
            @JsonProperty("maxResults") long maxResults,
            @JsonProperty("nextToken") String nextToken) {
        this.query = query == null ? "" : query;
        this.maxResults = maxResults;
        this.nextToken = nextToken == null ? "" : nextToken;
    }
}
