// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** SearchPlaylistsInput selects one Spotify playlist catalog search page. */
public final class SearchPlaylistsInput {
    /** Query is nonempty search text; do not place secrets in it. */
    public final String query;

    /**
     * Market is an optional two-letter ISO country code; blank uses the authorized user's country.
     */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String market;

    /** Limit is 1 through 10 in current Spotify development mode; zero uses 10. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long limit;

    /** Offset is the zero-based starting playlist position. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long offset;

    /** Construct the typed Spotify SearchPlaylistsInput value. */
    @JsonCreator
    public SearchPlaylistsInput(
            @JsonProperty("query") String query,
            @JsonProperty("market") String market,
            @JsonProperty("limit") long limit,
            @JsonProperty("offset") long offset) {
        this.query = query == null ? "" : query;
        this.market = market == null ? "" : market;
        this.limit = limit;
        this.offset = offset;
    }
}
