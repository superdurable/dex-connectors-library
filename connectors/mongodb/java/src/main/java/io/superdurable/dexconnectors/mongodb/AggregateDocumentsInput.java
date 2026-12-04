// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mongodb;

import com.fasterxml.jackson.annotation.*;
import com.fasterxml.jackson.databind.node.ObjectNode;

import java.util.*;

/** Select a collection and a read-only aggregation pipeline. */
public final class AggregateDocumentsInput {
    /** Collection name in the configured database. */
    public final String collection;

    /** One to twenty ordered read-only stages. */
    public final List<ObjectNode> pipeline;

    /** Construct the wire value. */
    @JsonCreator
    public AggregateDocumentsInput(
            @JsonProperty("collection") String collection,
            @JsonProperty("pipeline") List<ObjectNode> pipeline) {
        this.collection = collection;
        this.pipeline = pipeline == null ? Collections.emptyList() : pipeline;
    }
}
