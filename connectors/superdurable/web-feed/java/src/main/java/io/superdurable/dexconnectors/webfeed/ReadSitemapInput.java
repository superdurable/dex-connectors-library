// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webfeed;

import com.fasterxml.jackson.annotation.*;

/**
 * ReadSitemapInput selects one sitemap, the entries to keep, and optionally the validators of a
 * previous read.
 */
public final class ReadSitemapInput {
    /**
     * URL is the absolute http or https URL of the sitemap, such as
     * https://www.example.com/sitemap.xml or a .xml.gz file. An http URL is requested over https at
     * the same host.
     */
    public final String url;

    /**
     * PathPrefix keeps only urlset entries whose URL path starts with it, compared
     * case-sensitively, such as /blog/. It must start with a slash. Empty keeps every path. It does
     * not filter a sitemap index.
     */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String pathPrefix;

    /**
     * LastModifiedAfter keeps only urlset entries whose lastmod, or Google News publication date
     * when lastmod is missing, is strictly after it. Entries with neither never match. Nil keeps
     * entries of any date. It does not filter a sitemap index.
     */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String lastModifiedAfter;

    /**
     * Limit bounds the returned entries or child sitemaps, from 1 through 2000. Zero selects 200.
     */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final int limit;

    /**
     * ETag is the etag a previous read of this sitemap returned. The connector sends it as
     * If-None-Match. Empty sends no If-None-Match header.
     */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String etag;

    /**
     * LastModified is the lastModified a previous read of this sitemap returned, an HTTP date. The
     * connector sends it as If-Modified-Since. Empty sends no If-Modified-Since header.
     */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String lastModified;

    /** Construct the typed ReadSitemapInput value. */
    @JsonCreator
    public ReadSitemapInput(
            @JsonProperty("url") String url,
            @JsonProperty("pathPrefix") String pathPrefix,
            @JsonProperty("lastModifiedAfter") String lastModifiedAfter,
            @JsonProperty("limit") int limit,
            @JsonProperty("etag") String etag,
            @JsonProperty("lastModified") String lastModified) {
        this.url = url == null ? "" : url;
        this.pathPrefix = pathPrefix == null ? "" : pathPrefix;
        this.lastModifiedAfter = lastModifiedAfter == null ? "" : lastModifiedAfter;
        this.limit = limit;
        this.etag = etag == null ? "" : etag;
        this.lastModified = lastModified == null ? "" : lastModified;
    }

    static ReadSitemapInput empty() {
        return new ReadSitemapInput(null, null, null, 0, null, null);
    }
}
