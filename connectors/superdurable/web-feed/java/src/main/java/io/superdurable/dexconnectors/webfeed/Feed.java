// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webfeed;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/**
 * Text fields are untrusted provider text with HTML removed; escape them before rendering as HTML.
 */
public final class Feed {
    /** Format is the syndication format of the document. It is empty for notModified. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String format;

    /** Title is the feed title as plain text. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String title;

    /** SiteURL is the absolute URL of the site the feed belongs to, when the feed names one. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String siteUrl;

    /** Description is the feed description or subtitle as plain text, at most 1000 code points. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String description;

    /**
     * UpdatedAt is the feed-level update time in UTC: Atom updated, or RSS lastBuildDate or
     * pubDate.
     */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String updatedAt;

    /**
     * FinalURL is the https URL that served the response after redirects. A poller may store it in
     * place of the requested URL.
     */
    public final String finalUrl;

    /**
     * ETag is the response's ETag header. Pass it as the next read's etag. Empty when the site sent
     * none.
     */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String etag;

    /**
     * LastModified is the response's Last-Modified header. Pass it as the next read's lastModified.
     * Empty when the site sent none.
     */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String lastModified;

    /** FetchedAt is the UTC time the Worker read the response. */
    public final String fetchedAt;

    /**
     * Items holds at most the requested limit of entries in document order, which is usually newest
     * first.
     */
    public final List<FeedItem> items;

    /** ItemCount is the number of entries in the whole document. */
    public final int itemCount;

    /** HasMore reports that the document held more entries than Items. */
    public final boolean hasMore;

    /** Construct the typed Feed value. */
    @JsonCreator
    public Feed(
            @JsonProperty("format") String format,
            @JsonProperty("title") String title,
            @JsonProperty("siteUrl") String siteUrl,
            @JsonProperty("description") String description,
            @JsonProperty("updatedAt") String updatedAt,
            @JsonProperty("finalUrl") String finalUrl,
            @JsonProperty("etag") String etag,
            @JsonProperty("lastModified") String lastModified,
            @JsonProperty("fetchedAt") String fetchedAt,
            @JsonProperty("items") List<FeedItem> items,
            @JsonProperty("itemCount") int itemCount,
            @JsonProperty("hasMore") boolean hasMore) {
        this.format = format == null ? "" : format;
        this.title = title == null ? "" : title;
        this.siteUrl = siteUrl == null ? "" : siteUrl;
        this.description = description == null ? "" : description;
        this.updatedAt = updatedAt == null ? "" : updatedAt;
        this.finalUrl = finalUrl == null ? "" : finalUrl;
        this.etag = etag == null ? "" : etag;
        this.lastModified = lastModified == null ? "" : lastModified;
        this.fetchedAt = fetchedAt == null ? "0001-01-01T00:00:00Z" : fetchedAt;
        this.items = items == null ? Collections.emptyList() : items;
        this.itemCount = itemCount;
        this.hasMore = hasMore;
    }

    static Feed empty() {
        return new Feed(null, null, null, null, null, null, null, null, null, null, 0, false);
    }
}
