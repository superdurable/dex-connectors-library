// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.cohere;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** RerankInput asks Cohere to rank documents for a text query. */
public final class RerankInput {
    /** Model is a Cohere Rerank model ID. */
    @JsonProperty("model")
    public final String model;

    /** Query is the relevance question. */
    @JsonProperty("query")
    public final String query;

    /** Documents are text passages to rank, in original order. */
    @JsonProperty("documents")
    public final List<String> documents;

    /** TopN limits returned results; zero returns all. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    @JsonProperty("top_n")
    public final long topN;

    /** Construct RerankInput from its wire fields. */
    @JsonCreator
    public RerankInput(
            @JsonProperty("model") String model,
            @JsonProperty("query") String query,
            @JsonProperty("documents") List<String> documents,
            @JsonProperty("top_n") long topN) {
        this.model = model == null ? "" : model;
        this.query = query == null ? "" : query;
        this.documents = documents == null ? Collections.emptyList() : documents;
        this.topN = topN;
    }
}
