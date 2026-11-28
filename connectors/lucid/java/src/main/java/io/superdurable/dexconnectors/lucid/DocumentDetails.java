// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lucid;

import com.fasterxml.jackson.annotation.*;

/** Document metadata visible to the requesting principal. */
public final class DocumentDetails {
    /** Document UUID. */
    public final String id;

    /** Document title. */
    public final String title;

    /** Lucid product that owns this document. */
    public final String product;

    /** Latest nonnegative document version. */
    public final long version;

    /** Nonnegative number of document pages. */
    public final long pageCount;

    /** Whether the requesting principal can edit the document. */
    public final boolean canEdit;

    /** Construct this document result. */
    @JsonCreator
    public DocumentDetails(
            @JsonProperty("id") String id,
            @JsonProperty("title") String title,
            @JsonProperty("product") String product,
            @JsonProperty("version") long version,
            @JsonProperty("pageCount") long pageCount,
            @JsonProperty("canEdit") boolean canEdit) {
        this.id = id == null ? "" : id;
        this.title = title == null ? "" : title;
        this.product = product == null ? "" : product;
        this.version = version;
        this.pageCount = pageCount;
        this.canEdit = canEdit;
    }
}
