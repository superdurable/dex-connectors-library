// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lucid;

import com.fasterxml.jackson.annotation.*;

/** Look up one document. */
public final class GetDocumentInput {
    /** Lucid document UUID. */
    public final String id;

    /** Construct this operation input. */
    @JsonCreator
    public GetDocumentInput(@JsonProperty("id") String id) {
        this.id = id == null ? "" : id;
    }
}
