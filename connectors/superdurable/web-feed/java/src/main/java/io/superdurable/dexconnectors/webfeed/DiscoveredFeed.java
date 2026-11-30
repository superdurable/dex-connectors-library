// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webfeed;

import com.fasterxml.jackson.annotation.*;

/** DiscoveredFeed is one link rel=alternate element that names a feed media type. */
public final class DiscoveredFeed {
    /**
     * URL is the absolute feed URL without a fragment, resolved against the page's base element and
     * final URL. Read it with readFeed.
     */
    public final String url;

    /** Title is the link element's title attribute, when present. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String title;

    /** MediaType is application/rss+xml, application/atom+xml, or application/feed+json. */
    public final String mediaType;

    /** Construct the typed DiscoveredFeed value. */
    @JsonCreator
    public DiscoveredFeed(
            @JsonProperty("url") String url,
            @JsonProperty("title") String title,
            @JsonProperty("mediaType") String mediaType) {
        this.url = url == null ? "" : url;
        this.title = title == null ? "" : title;
        this.mediaType = mediaType == null ? "" : mediaType;
    }

    static DiscoveredFeed empty() {
        return new DiscoveredFeed(null, null, null);
    }
}
