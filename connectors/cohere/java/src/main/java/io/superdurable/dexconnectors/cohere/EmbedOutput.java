// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.cohere;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** EmbedOutput contains float embeddings in input order. */
public final class EmbedOutput {
    /** ID is Cohere's embedding response ID. */
    @JsonProperty("id")
    public final String id;

    /** Embeddings contains one float vector per text. */
    @JsonProperty("embeddings")
    public final List<List<Double>> embeddings;

    /** Construct EmbedOutput from its wire fields. */
    @JsonCreator
    public EmbedOutput(
            @JsonProperty("id") String id,
            @JsonProperty("embeddings") List<List<Double>> embeddings) {
        this.id = id == null ? "" : id;
        this.embeddings = embeddings == null ? Collections.emptyList() : embeddings;
    }
}
