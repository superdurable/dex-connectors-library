// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webfeed;

import com.fasterxml.jackson.annotation.*;

/**
 * ReadFeedInput selects one feed document and, optionally, the validators of a previous read of it.
 */
public final class ReadFeedInput {
    /**
     * URL is the absolute http or https URL of the feed document, such as
     * https://go.dev/blog/feed.atom. An http URL is requested over https at the same host; a
     * fragment is ignored.
     */
    public final String url;

    /**
     * ETag is the etag a previous read of this feed returned. The connector sends it as
     * If-None-Match. Empty sends no If-None-Match header.
     */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String etag;

    /**
     * LastModified is the lastModified a previous read of this feed returned, an HTTP date. The
     * connector sends it as If-Modified-Since. Empty sends no If-Modified-Since header.
     */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String lastModified;

    /** Limit bounds the returned items, from 1 through 200, in document order. Zero selects 50. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final int limit;

    /**
     * MaxSummaryCharacters bounds each item summary in Unicode code points, from 1 through 4000.
     * Zero selects 500.
     */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final int maxSummaryCharacters;

    /** Construct the typed ReadFeedInput value. */
    @JsonCreator
    public ReadFeedInput(
            @JsonProperty("url") String url,
            @JsonProperty("etag") String etag,
            @JsonProperty("lastModified") String lastModified,
            @JsonProperty("limit") int limit,
            @JsonProperty("maxSummaryCharacters") int maxSummaryCharacters) {
        this.url = url == null ? "" : url;
        this.etag = etag == null ? "" : etag;
        this.lastModified = lastModified == null ? "" : lastModified;
        this.limit = limit;
        this.maxSummaryCharacters = maxSummaryCharacters;
    }

    static ReadFeedInput empty() {
        return new ReadFeedInput(null, null, null, 0, 0);
    }
}
