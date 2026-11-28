// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.instagrambusiness;

import com.fasterxml.jackson.annotation.*;

/** Public Instagram media metadata. */
public final class InstagramMedia {
    /** Stable media ID. */
    public final String id;

    /** Caption, or empty if absent. */
    public final String caption;

    /** Raw publication timestamp from Meta. */
    public final String timestamp;

    /** Public HTTPS permalink, or empty if absent. */
    public final String permalink;

    /** Media type reported by Meta. */
    public final String mediaType;

    /** Construct the wire value for this result. */
    @JsonCreator
    public InstagramMedia(
            @JsonProperty("id") String id,
            @JsonProperty("caption") String caption,
            @JsonProperty("timestamp") String timestamp,
            @JsonProperty("permalink") String permalink,
            @JsonProperty("mediaType") String mediaType) {
        this.id = id == null ? "" : id;
        this.caption = caption == null ? "" : caption;
        this.timestamp = timestamp == null ? "" : timestamp;
        this.permalink = permalink == null ? "" : permalink;
        this.mediaType = mediaType == null ? "" : mediaType;
    }
}
