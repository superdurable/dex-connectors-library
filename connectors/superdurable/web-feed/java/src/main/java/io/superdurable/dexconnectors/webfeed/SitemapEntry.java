// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webfeed;

import com.fasterxml.jackson.annotation.*;

/** SitemapEntry is one url element of a urlset. */
public final class SitemapEntry {
    /** URL is the absolute http or https page URL from loc. */
    public final String url;

    /** LastModifiedAt is the entry's lastmod in UTC, when present and readable. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String lastModifiedAt;

    /** NewsTitle is the Google News sitemap title of the article, when present. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String newsTitle;

    /**
     * NewsPublishedAt is the Google News sitemap publication date in UTC, when present and
     * readable.
     */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String newsPublishedAt;

    /** Construct the typed SitemapEntry value. */
    @JsonCreator
    public SitemapEntry(
            @JsonProperty("url") String url,
            @JsonProperty("lastModifiedAt") String lastModifiedAt,
            @JsonProperty("newsTitle") String newsTitle,
            @JsonProperty("newsPublishedAt") String newsPublishedAt) {
        this.url = url == null ? "" : url;
        this.lastModifiedAt = lastModifiedAt == null ? "" : lastModifiedAt;
        this.newsTitle = newsTitle == null ? "" : newsTitle;
        this.newsPublishedAt = newsPublishedAt == null ? "" : newsPublishedAt;
    }

    static SitemapEntry empty() {
        return new SitemapEntry(null, null, null, null);
    }
}
