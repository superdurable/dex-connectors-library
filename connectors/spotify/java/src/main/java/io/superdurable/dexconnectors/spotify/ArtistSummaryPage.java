// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** ArtistSummaryPage is one bounded page of artist summaries. */
public final class ArtistSummaryPage {
    /** Artists are the matching artists in provider order. */
    public final List<ArtistSummary> artists;

    /** Limit is the page size returned by Spotify. */
    public final long limit;

    /** Offset is the zero-based page start. */
    public final long offset;

    /** Total is Spotify's matching artist count. */
    public final long total;

    /** NextOffset is the next page start, omitted at the end. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long nextOffset;

    /** Construct the typed Spotify ArtistSummaryPage value. */
    @JsonCreator
    public ArtistSummaryPage(
            @JsonProperty("artists") List<ArtistSummary> artists,
            @JsonProperty("limit") long limit,
            @JsonProperty("offset") long offset,
            @JsonProperty("total") long total,
            @JsonProperty("nextOffset") long nextOffset) {
        this.artists =
                artists == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(artists));
        this.limit = limit;
        this.offset = offset;
        this.total = total;
        this.nextOffset = nextOffset;
    }
}
