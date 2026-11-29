// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.cohere;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** RerankOutput contains document indices sorted by relevance. */
public final class RerankOutput {
    /** Results are the ranked document indices and scores. */
    @JsonProperty("results")
    public final List<RankedDocument> results;

    /** Construct RerankOutput from its wire fields. */
    @JsonCreator
    public RerankOutput(@JsonProperty("results") List<RankedDocument> results) {
        this.results = results == null ? Collections.emptyList() : results;
    }
}
