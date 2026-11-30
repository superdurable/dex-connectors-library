// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webfeed;

import com.fasterxml.jackson.annotation.*;

/** StructuredDataMetadata holds the fields of one JSON-LD node. */
public final class StructuredDataMetadata {
    /** Type is the node's first @type, such as BlogPosting. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String type;

    /** Headline is the node's headline, or its name when it has no headline. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String headline;

    /** DatePublished is the node's datePublished in UTC. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String datePublished;

    /** DateModified is the node's dateModified in UTC. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String dateModified;

    /** Construct the typed StructuredDataMetadata value. */
    @JsonCreator
    public StructuredDataMetadata(
            @JsonProperty("type") String type,
            @JsonProperty("headline") String headline,
            @JsonProperty("datePublished") String datePublished,
            @JsonProperty("dateModified") String dateModified) {
        this.type = type == null ? "" : type;
        this.headline = headline == null ? "" : headline;
        this.datePublished = datePublished == null ? "" : datePublished;
        this.dateModified = dateModified == null ? "" : dateModified;
    }

    static StructuredDataMetadata empty() {
        return new StructuredDataMetadata(null, null, null, null);
    }
}
