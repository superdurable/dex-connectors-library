// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webfeed;

import com.fasterxml.jackson.annotation.*;

/**
 * ReadPageInput selects one article page and, optionally, the validators of a previous read of it.
 */
public final class ReadPageInput {
    /**
     * URL is the absolute http or https URL of one article or blog post page, such as a post URL
     * from readFeed or readSitemap. An http URL is requested over https at the same host; a
     * fragment is ignored.
     */
    public final String url;

    /**
     * ETag is the etag a previous read of this page returned. The connector sends it as
     * If-None-Match. Empty sends no If-None-Match header.
     */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String etag;

    /**
     * LastModified is the lastModified a previous read of this page returned, an HTTP date. The
     * connector sends it as If-Modified-Since. Empty sends no If-Modified-Since header.
     */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String lastModified;

    /**
     * MaxTextCharacters bounds Text in Unicode code points, from 1 through 100000. Zero selects
     * 20000.
     */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final int maxTextCharacters;

    /** Construct the typed ReadPageInput value. */
    @JsonCreator
    public ReadPageInput(
            @JsonProperty("url") String url,
            @JsonProperty("etag") String etag,
            @JsonProperty("lastModified") String lastModified,
            @JsonProperty("maxTextCharacters") int maxTextCharacters) {
        this.url = url == null ? "" : url;
        this.etag = etag == null ? "" : etag;
        this.lastModified = lastModified == null ? "" : lastModified;
        this.maxTextCharacters = maxTextCharacters;
    }

    static ReadPageInput empty() {
        return new ReadPageInput(null, null, null, 0);
    }
}
