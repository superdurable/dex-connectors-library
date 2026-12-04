// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webfeed;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** FeedItem is one RSS item, Atom entry, or JSON Feed item. */
public final class FeedItem {
    /**
     * ID is the entry's stable identity: the RSS guid, Atom id, RDF rdf:about, or JSON Feed id;
     * else its link; else a sha256: digest of its title and dates. An identity longer than 2048
     * bytes is replaced by its sha256: digest.
     */
    public final String id;

    /** Title is the entry title as plain text, at most 500 code points. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String title;

    /**
     * Link is the absolute http or https URL of the entry's page, resolved against xml:base and the
     * feed URL.
     */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String link;

    /** PublishedAt is the entry's publication time in UTC, when the feed states a readable one. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String publishedAt;

    /** UpdatedAt is the entry's last update time in UTC, when the feed states a readable one. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String updatedAt;

    /**
     * Summary is the entry summary, or its content when there is no summary, as plain text within
     * the requested bound. A cut summary ends with an ellipsis.
     */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String summary;

    /** Authors holds up to 20 author names, each at most 200 code points. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> authors;

    /** Categories holds up to 20 distinct categories or tags, each at most 200 code points. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> categories;

    /** Construct the typed FeedItem value. */
    @JsonCreator
    public FeedItem(
            @JsonProperty("id") String id,
            @JsonProperty("title") String title,
            @JsonProperty("link") String link,
            @JsonProperty("publishedAt") String publishedAt,
            @JsonProperty("updatedAt") String updatedAt,
            @JsonProperty("summary") String summary,
            @JsonProperty("authors") List<String> authors,
            @JsonProperty("categories") List<String> categories) {
        this.id = id == null ? "" : id;
        this.title = title == null ? "" : title;
        this.link = link == null ? "" : link;
        this.publishedAt = publishedAt == null ? "" : publishedAt;
        this.updatedAt = updatedAt == null ? "" : updatedAt;
        this.summary = summary == null ? "" : summary;
        this.authors = authors == null ? Collections.emptyList() : authors;
        this.categories = categories == null ? Collections.emptyList() : categories;
    }

    static FeedItem empty() {
        return new FeedItem(null, null, null, null, null, null, null, null);
    }
}
