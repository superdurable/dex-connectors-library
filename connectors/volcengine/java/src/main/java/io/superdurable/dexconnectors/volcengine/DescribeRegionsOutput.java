// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.volcengine;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** ECS regions returned by Volcengine. */
public final class DescribeRegionsOutput {
    /** Region IDs in provider order. */
    public final List<String> regionIds;

    /** Continuation token or empty on the final page. */
    public final String nextToken;

    /** Construct the region result. */
    @JsonCreator
    public DescribeRegionsOutput(
            @JsonProperty("regionIds") List<String> regionIds,
            @JsonProperty("nextToken") String nextToken) {
        this.regionIds = Collections.unmodifiableList(new ArrayList<>(regionIds));
        this.nextToken = nextToken == null ? "" : nextToken;
    }
}
