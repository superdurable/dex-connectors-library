// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kuaishou;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Public metadata of one authorized video. */
public final class UserVideo {
    /** Stable provider video identifier. */
    public final String photoID;

    /** Provider title or caption. */
    public final String caption;

    /** Video creation time in Unix milliseconds. */
    public final long createdAtMilliseconds;

    /** Reported number of likes. */
    public final long likeCount;

    /** Reported number of comments. */
    public final long commentCount;

    /** Reported number of views. */
    public final long viewCount;

    /** Whether the video is still processing. */
    public final boolean pending;

    /** Construct a UserVideo from its public fields. */
    @JsonCreator
    public UserVideo(
            @JsonProperty("photoID") String photoID,
            @JsonProperty("caption") String caption,
            @JsonProperty("createdAtMilliseconds") long createdAtMilliseconds,
            @JsonProperty("likeCount") long likeCount,
            @JsonProperty("commentCount") long commentCount,
            @JsonProperty("viewCount") long viewCount,
            @JsonProperty("pending") boolean pending) {
        this.photoID = photoID;
        this.caption = caption;
        this.createdAtMilliseconds = createdAtMilliseconds;
        this.likeCount = likeCount;
        this.commentCount = commentCount;
        this.viewCount = viewCount;
        this.pending = pending;
    }
}
