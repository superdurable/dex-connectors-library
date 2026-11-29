// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.volcengine;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Selection for the ECS regions query. */
public final class DescribeRegionsInput {
    /** Maximum page size, from 1 to 20. Zero selects 10. */
    public final long maxResults;

    /** Continuation token from the previous page or empty for the first page. */
    public final String nextToken;

    /** Construct the region selection. */
    @JsonCreator
    public DescribeRegionsInput(
            @JsonProperty("maxResults") long maxResults,
            @JsonProperty("nextToken") String nextToken) {
        this.maxResults = maxResults;
        this.nextToken = nextToken == null ? "" : nextToken;
    }
}
