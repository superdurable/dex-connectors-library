// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lucid;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** One page of document metadata. */
public final class DocumentsPage {
    /** Document IDs and titles in provider order. */
    public final List<DocumentMetadata> documents;

    /** Opaque cursor, empty on the final page. */
    public final String nextPageToken;

    /** Construct this document result. */
    @JsonCreator
    public DocumentsPage(
            @JsonProperty("documents") List<DocumentMetadata> documents,
            @JsonProperty("nextPageToken") String nextPageToken) {
        this.documents = documents;
        this.nextPageToken = nextPageToken == null ? "" : nextPageToken;
    }
}
