// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webfeed;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/**
 * Sitemap is one parsed sitemap, or only the refreshed validators when the branch is notModified.
 */
public final class Sitemap {
    /** Kind is urlset or sitemapIndex. It is empty for notModified. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String kind;

    /** FinalURL is the https URL that served the sitemap after redirects. */
    public final String finalUrl;

    /**
     * Entries holds, for a urlset, the matching page entries newest first: entries with a date by
     * that date descending, then undated entries in document order. It is empty for an index.
     */
    public final List<SitemapEntry> entries;

    /**
     * Sitemaps holds, for an index, its child sitemaps ordered the same way. Read each with
     * readSitemap. It is empty for a urlset.
     */
    public final List<ChildSitemap> sitemaps;

    /**
     * TotalEntryCount is the number of url or sitemap entries with a usable URL in the whole
     * document.
     */
    public final int totalEntryCount;

    /**
     * MatchedEntryCount is the number of entries that pass pathPrefix and lastModifiedAfter; for an
     * index it equals TotalEntryCount.
     */
    public final int matchedEntryCount;

    /** HasMore reports that more entries matched than the limit returned; the newest are kept. */
    public final boolean hasMore;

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

    /** Construct the typed Sitemap value. */
    @JsonCreator
    public Sitemap(
            @JsonProperty("kind") String kind,
            @JsonProperty("finalUrl") String finalUrl,
            @JsonProperty("entries") List<SitemapEntry> entries,
            @JsonProperty("sitemaps") List<ChildSitemap> sitemaps,
            @JsonProperty("totalEntryCount") int totalEntryCount,
            @JsonProperty("matchedEntryCount") int matchedEntryCount,
            @JsonProperty("hasMore") boolean hasMore,
            @JsonProperty("etag") String etag,
            @JsonProperty("lastModified") String lastModified,
            @JsonProperty("fetchedAt") String fetchedAt) {
        this.kind = kind == null ? "" : kind;
        this.finalUrl = finalUrl == null ? "" : finalUrl;
        this.entries = entries == null ? Collections.emptyList() : entries;
        this.sitemaps = sitemaps == null ? Collections.emptyList() : sitemaps;
        this.totalEntryCount = totalEntryCount;
        this.matchedEntryCount = matchedEntryCount;
        this.hasMore = hasMore;
        this.etag = etag == null ? "" : etag;
        this.lastModified = lastModified == null ? "" : lastModified;
        this.fetchedAt = fetchedAt == null ? "0001-01-01T00:00:00Z" : fetchedAt;
    }

    static Sitemap empty() {
        return new Sitemap(null, null, null, null, 0, 0, false, null, null, null);
    }
}
