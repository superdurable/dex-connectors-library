// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.instagrambusiness;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** A bounded first or subsequent page of Instagram media. */
public final class MediaListPage {
    /** Media entries in provider order. */
    public final List<InstagramMedia> media;

    /** Opaque cursor for the next page, or empty when absent. */
    public final String nextCursor;

    /** Construct the wire value for this result. */
    @JsonCreator
    public MediaListPage(
            @JsonProperty("media") List<InstagramMedia> media,
            @JsonProperty("nextCursor") String nextCursor) {
        this.media = media;
        this.nextCursor = nextCursor == null ? "" : nextCursor;
    }
}
