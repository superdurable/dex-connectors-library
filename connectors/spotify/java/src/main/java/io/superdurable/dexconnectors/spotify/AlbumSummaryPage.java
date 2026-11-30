// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** AlbumSummaryPage is one bounded page of album summaries. */
public final class AlbumSummaryPage {
    /** Albums are the matching albums in provider order. */
    public final List<AlbumSummary> albums;

    /** Limit is the page size returned by Spotify. */
    public final long limit;

    /** Offset is the zero-based page start. */
    public final long offset;

    /** Total is Spotify's matching album count. */
    public final long total;

    /** NextOffset is the next page start, omitted at the end. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long nextOffset;

    /** Construct the typed Spotify AlbumSummaryPage value. */
    @JsonCreator
    public AlbumSummaryPage(
            @JsonProperty("albums") List<AlbumSummary> albums,
            @JsonProperty("limit") long limit,
            @JsonProperty("offset") long offset,
            @JsonProperty("total") long total,
            @JsonProperty("nextOffset") long nextOffset) {
        this.albums =
                albums == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(albums));
        this.limit = limit;
        this.offset = offset;
        this.total = total;
        this.nextOffset = nextOffset;
    }
}
