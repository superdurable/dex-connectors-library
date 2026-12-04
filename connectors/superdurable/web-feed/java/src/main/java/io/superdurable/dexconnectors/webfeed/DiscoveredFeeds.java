// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webfeed;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** DiscoveredFeeds lists the feeds one page advertises. Titles are untrusted provider text. */
public final class DiscoveredFeeds {
    /** FinalURL is the https URL that served the page after redirects. */
    public final String finalUrl;

    /** PageTitle is the page's title element as plain text. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String pageTitle;

    /**
     * Feeds holds up to 20 advertised feeds in page order without duplicates. Empty means the page
     * advertises none; a sitemap or a known feed path may still exist.
     */
    public final List<DiscoveredFeed> feeds;

    /**
     * IsTruncated reports that the page was longer than maxPageBytes and only its prefix was
     * searched.
     */
    public final boolean isTruncated;

    /** FetchedAt is the UTC time the Worker read the page. */
    public final String fetchedAt;

    /** Construct the typed DiscoveredFeeds value. */
    @JsonCreator
    public DiscoveredFeeds(
            @JsonProperty("finalUrl") String finalUrl,
            @JsonProperty("pageTitle") String pageTitle,
            @JsonProperty("feeds") List<DiscoveredFeed> feeds,
            @JsonProperty("isTruncated") boolean isTruncated,
            @JsonProperty("fetchedAt") String fetchedAt) {
        this.finalUrl = finalUrl == null ? "" : finalUrl;
        this.pageTitle = pageTitle == null ? "" : pageTitle;
        this.feeds = feeds == null ? Collections.emptyList() : feeds;
        this.isTruncated = isTruncated;
        this.fetchedAt = fetchedAt == null ? "0001-01-01T00:00:00Z" : fetchedAt;
    }

    static DiscoveredFeeds empty() {
        return new DiscoveredFeeds(null, null, null, false, null);
    }
}
