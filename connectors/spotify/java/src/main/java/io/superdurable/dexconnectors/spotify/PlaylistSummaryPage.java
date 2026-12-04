// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** PlaylistSummaryPage is one bounded page of playlist metadata. */
public final class PlaylistSummaryPage {
    /** Playlists are the available playlists in provider order. */
    public final List<PlaylistSummary> playlists;

    /** Limit is the page size. */
    public final long limit;

    /** Offset is the zero-based starting position. */
    public final long offset;

    /** Total is Spotify's total matching playlist count. */
    public final long total;

    /** NextOffset is the next page start, omitted at the end. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long nextOffset;

    /** Construct the typed Spotify PlaylistSummaryPage value. */
    @JsonCreator
    public PlaylistSummaryPage(
            @JsonProperty("playlists") List<PlaylistSummary> playlists,
            @JsonProperty("limit") long limit,
            @JsonProperty("offset") long offset,
            @JsonProperty("total") long total,
            @JsonProperty("nextOffset") long nextOffset) {
        this.playlists =
                playlists == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(playlists));
        this.limit = limit;
        this.offset = offset;
        this.total = total;
        this.nextOffset = nextOffset;
    }
}
