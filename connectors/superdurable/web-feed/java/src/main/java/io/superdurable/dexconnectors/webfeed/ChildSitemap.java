// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webfeed;

import com.fasterxml.jackson.annotation.*;

/** ChildSitemap is one sitemap element of a sitemap index. */
public final class ChildSitemap {
    /** URL is the absolute http or https URL of the child sitemap from loc. */
    public final String url;

    /** LastModifiedAt is the child's lastmod in UTC, when present and readable. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String lastModifiedAt;

    /** Construct the typed ChildSitemap value. */
    @JsonCreator
    public ChildSitemap(
            @JsonProperty("url") String url,
            @JsonProperty("lastModifiedAt") String lastModifiedAt) {
        this.url = url == null ? "" : url;
        this.lastModifiedAt = lastModifiedAt == null ? "" : lastModifiedAt;
    }

    static ChildSitemap empty() {
        return new ChildSitemap(null, null);
    }
}
