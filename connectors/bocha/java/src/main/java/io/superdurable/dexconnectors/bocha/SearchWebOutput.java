// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.bocha;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Matching results in provider order. */
public final class SearchWebOutput {
    /** Bounded matching results. */
    public final List<WebResult> results;

    /** Construct the value used by Dex. */
    @JsonCreator
    public SearchWebOutput(@JsonProperty("results") List<WebResult> results) {
        this.results = Collections.unmodifiableList(new ArrayList<>(results));
    }
}
