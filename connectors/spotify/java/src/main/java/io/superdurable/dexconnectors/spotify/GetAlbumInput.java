// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** GetAlbumInput identifies one Spotify album and an optional market. */
public final class GetAlbumInput {
    /** AlbumID is the 22-character ID from a Spotify album URL. */
    public final String albumId;

    /**
     * Market is an optional two-letter ISO country code; blank uses the authorized user's country.
     */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String market;

    /** Construct the typed Spotify GetAlbumInput value. */
    @JsonCreator
    public GetAlbumInput(
            @JsonProperty("albumId") String albumId, @JsonProperty("market") String market) {
        this.albumId = albumId == null ? "" : albumId;
        this.market = market == null ? "" : market;
    }
}
