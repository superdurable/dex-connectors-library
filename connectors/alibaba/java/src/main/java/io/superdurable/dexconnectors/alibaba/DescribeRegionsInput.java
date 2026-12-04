// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.alibaba;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Selection for the ECS regions query. */
public final class DescribeRegionsInput {
    /** Construct the region selection. */
    @JsonCreator
    public DescribeRegionsInput() {}

    /** Serialize the parameterless query as an empty JSON object. */
    @JsonValue
    public Map<String, Object> asObject() {
        return Collections.emptyMap();
    }
}
