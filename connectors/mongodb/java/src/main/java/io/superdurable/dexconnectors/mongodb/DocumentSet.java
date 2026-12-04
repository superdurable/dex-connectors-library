// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mongodb;

import com.fasterxml.jackson.annotation.*;
import com.fasterxml.jackson.databind.node.ObjectNode;

import java.util.*;

/** Bounded MongoDB results encoded as canonical Extended JSON. */
public final class DocumentSet {
    /** Documents in cursor order, including the retained prefix on truncation. */
    public final List<ObjectNode> documents;

    /** Construct the wire value. */
    @JsonCreator
    public DocumentSet(@JsonProperty("documents") List<ObjectNode> documents) {
        this.documents = documents == null ? Collections.emptyList() : documents;
    }
}
