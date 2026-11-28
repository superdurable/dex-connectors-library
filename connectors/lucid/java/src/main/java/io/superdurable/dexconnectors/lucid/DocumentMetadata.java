// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lucid;

import com.fasterxml.jackson.annotation.*;

/** Public identity and title of a document. */
public final class DocumentMetadata {
    /** Provider document ID. */
    public final String id;

    /** Document title. */
    public final String title;

    /** Construct this document result. */
    @JsonCreator
    public DocumentMetadata(@JsonProperty("id") String id, @JsonProperty("title") String title) {
        this.id = id == null ? "" : id;
        this.title = title == null ? "" : title;
    }
}
