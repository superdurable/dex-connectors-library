// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webfeed;

import com.fasterxml.jackson.annotation.*;

/** OpenGraphMetadata holds the Open Graph properties of one page. */
public final class OpenGraphMetadata {
    /** Title is og:title. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String title;

    /** Description is og:description. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String description;

    /**
     * ImageURL is the absolute og:image URL, or og:image:secure_url or og:image:url when og:image
     * is missing.
     */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String imageUrl;

    /** Type is og:type, such as article or website. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String type;

    /** SiteName is og:site_name. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String siteName;

    /** Construct the typed OpenGraphMetadata value. */
    @JsonCreator
    public OpenGraphMetadata(
            @JsonProperty("title") String title,
            @JsonProperty("description") String description,
            @JsonProperty("imageUrl") String imageUrl,
            @JsonProperty("type") String type,
            @JsonProperty("siteName") String siteName) {
        this.title = title == null ? "" : title;
        this.description = description == null ? "" : description;
        this.imageUrl = imageUrl == null ? "" : imageUrl;
        this.type = type == null ? "" : type;
        this.siteName = siteName == null ? "" : siteName;
    }

    static OpenGraphMetadata empty() {
        return new OpenGraphMetadata(null, null, null, null, null);
    }
}
