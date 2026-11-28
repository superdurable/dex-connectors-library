// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mongodb;

import com.fasterxml.jackson.annotation.*;
import com.fasterxml.jackson.databind.node.ObjectNode;

import java.util.*;

/** Select a collection and an optional Extended JSON filter. */
public final class FindDocumentsInput {
    /** Collection name in the configured database. */
    public final String collection;

    /** Extended JSON match expression. Null matches every document. */
    public final ObjectNode filter;

    /** Construct the wire value. */
    @JsonCreator
    public FindDocumentsInput(
            @JsonProperty("collection") String collection,
            @JsonProperty("filter") ObjectNode filter) {
        this.collection = collection;
        this.filter = filter;
    }
}
