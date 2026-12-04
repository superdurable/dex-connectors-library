// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.alibaba;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** ECS regions returned by Alibaba. */
public final class DescribeRegionsOutput {
    /** All regions in provider order, including sold-out regions. */
    public final List<ECSRegion> regions;

    /** Construct the region result. */
    @JsonCreator
    public DescribeRegionsOutput(@JsonProperty("regions") List<ECSRegion> regions) {
        this.regions = Collections.unmodifiableList(new ArrayList<>(regions));
    }
}
