// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mixpanel;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** ListSavedCohortsInput bounds the number of saved cohorts returned to a Flow. */
public final class ListSavedCohortsInput {
    /** Limit is the maximum number of cohorts, from 1 through 1000. */
    public final int limit;

    /** Construct the ListSavedCohortsInput wire value. */
    @JsonCreator
    public ListSavedCohortsInput(@JsonProperty("limit") int limit) {
        this.limit = limit;
    }
}
