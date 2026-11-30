// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** ListPlaylistTracksInput selects one bounded page of Spotify playlist tracks. */
public final class ListPlaylistTracksInput {
    /** PlaylistID is the 22-character Spotify playlist identifier. */
    public final String playlistId;

    /**
     * Market is an optional ISO 3166-1 alpha-2 country code. Spotify prefers the authorized user's
     * country.
     */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String market;

    /** Limit is 1 through 50. Zero selects Spotify's default page size of 20. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long limit;

    /** Offset is the zero-based playlist item offset. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long offset;

    /** Construct the typed Spotify ListPlaylistTracksInput value. */
    @JsonCreator
    public ListPlaylistTracksInput(
            @JsonProperty("playlistId") String playlistId,
            @JsonProperty("market") String market,
            @JsonProperty("limit") long limit,
            @JsonProperty("offset") long offset) {
        this.playlistId = playlistId == null ? "" : playlistId;
        this.market = market == null ? "" : market;
        this.limit = limit;
        this.offset = offset;
    }
}
