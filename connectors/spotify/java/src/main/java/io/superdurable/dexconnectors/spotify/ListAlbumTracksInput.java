// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** ListAlbumTracksInput selects a bounded page of one album's tracks. */
public final class ListAlbumTracksInput {
    /** AlbumID is the 22-character Spotify album identifier. */
    public final String albumId;

    /** Market is an optional two-letter ISO country code. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String market;

    /** Limit is 1 through 50; zero uses 20 tracks. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long limit;

    /** Offset is the zero-based start of the page. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long offset;

    /** Construct the typed Spotify ListAlbumTracksInput value. */
    @JsonCreator
    public ListAlbumTracksInput(
            @JsonProperty("albumId") String albumId,
            @JsonProperty("market") String market,
            @JsonProperty("limit") long limit,
            @JsonProperty("offset") long offset) {
        this.albumId = albumId == null ? "" : albumId;
        this.market = market == null ? "" : market;
        this.limit = limit;
        this.offset = offset;
    }
}
