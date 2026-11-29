// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.cohere;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** RankedDocument identifies one input document and its relevance score. */
public final class RankedDocument {
    /** Index is the document's zero-based position in the input. */
    @JsonProperty("index")
    public final long index;

    /** RelevanceScore is Cohere's score for that document. */
    @JsonProperty("relevanceScore")
    public final double relevanceScore;

    /** Construct RankedDocument from its wire fields. */
    @JsonCreator
    public RankedDocument(
            @JsonProperty("index") long index,
            @JsonProperty("relevanceScore") double relevanceScore) {
        this.index = index;
        this.relevanceScore = relevanceScore;
    }
}
