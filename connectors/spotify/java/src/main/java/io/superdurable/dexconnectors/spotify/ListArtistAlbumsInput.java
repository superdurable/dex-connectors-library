// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** ListArtistAlbumsInput selects one page of albums associated with an artist. */
public final class ListArtistAlbumsInput {
    /** ArtistID is the 22-character Spotify artist identifier. */
    public final String artistId;

    /** Market is an optional two-letter ISO country code. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String market;

    /** IncludeGroups optionally filters album, single, appears_on, and compilation groups. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> includeGroups;

    /** Limit is 1 through 50; zero uses 20 albums. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long limit;

    /** Offset is the zero-based page start. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long offset;

    /** Construct the typed Spotify ListArtistAlbumsInput value. */
    @JsonCreator
    public ListArtistAlbumsInput(
            @JsonProperty("artistId") String artistId,
            @JsonProperty("market") String market,
            @JsonProperty("includeGroups") List<String> includeGroups,
            @JsonProperty("limit") long limit,
            @JsonProperty("offset") long offset) {
        this.artistId = artistId == null ? "" : artistId;
        this.market = market == null ? "" : market;
        this.includeGroups =
                includeGroups == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(includeGroups));
        this.limit = limit;
        this.offset = offset;
    }
}
