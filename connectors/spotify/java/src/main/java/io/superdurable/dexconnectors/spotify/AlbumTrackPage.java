// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** AlbumTrackPage is one bounded page of tracks from an album. */
public final class AlbumTrackPage {
    /** AlbumID identifies the requested album. */
    public final String albumId;

    /** Tracks are the available tracks in provider order. */
    public final List<TrackSummary> tracks;

    /** Limit is the page size returned by Spotify. */
    public final long limit;

    /** Offset is the zero-based page start. */
    public final long offset;

    /** Total is the album's total track count. */
    public final long total;

    /** NextOffset is the next page start, omitted at the end. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long nextOffset;

    /** Construct the typed Spotify AlbumTrackPage value. */
    @JsonCreator
    public AlbumTrackPage(
            @JsonProperty("albumId") String albumId,
            @JsonProperty("tracks") List<TrackSummary> tracks,
            @JsonProperty("limit") long limit,
            @JsonProperty("offset") long offset,
            @JsonProperty("total") long total,
            @JsonProperty("nextOffset") long nextOffset) {
        this.albumId = albumId == null ? "" : albumId;
        this.tracks =
                tracks == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(tracks));
        this.limit = limit;
        this.offset = offset;
        this.total = total;
        this.nextOffset = nextOffset;
    }
}
