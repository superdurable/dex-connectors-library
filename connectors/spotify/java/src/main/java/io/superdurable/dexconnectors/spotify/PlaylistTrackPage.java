// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** PlaylistTrackPage is one bounded page of playlist tracks in Spotify order. */
public final class PlaylistTrackPage {
    /** PlaylistID is the requested Spotify playlist identifier. */
    public final String playlistId;

    /** Tracks contains available track items in playlist order. */
    public final List<PlaylistTrack> tracks;

    /** SkippedItems counts unavailable or non-track items omitted from Tracks. */
    public final long skippedItems;

    /** Limit is Spotify's page-size value for this response. */
    public final long limit;

    /** Offset is Spotify's zero-based offset for this response. */
    public final long offset;

    /** Total is Spotify's current playlist item count. */
    public final long total;

    /** NextOffset is the next page's zero-based offset, or zero when no page follows. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long nextOffset;

    /** Construct the typed Spotify PlaylistTrackPage value. */
    @JsonCreator
    public PlaylistTrackPage(
            @JsonProperty("playlistId") String playlistId,
            @JsonProperty("tracks") List<PlaylistTrack> tracks,
            @JsonProperty("skippedItems") long skippedItems,
            @JsonProperty("limit") long limit,
            @JsonProperty("offset") long offset,
            @JsonProperty("total") long total,
            @JsonProperty("nextOffset") long nextOffset) {
        this.playlistId = playlistId == null ? "" : playlistId;
        this.tracks =
                tracks == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(tracks));
        this.skippedItems = skippedItems;
        this.limit = limit;
        this.offset = offset;
        this.total = total;
        this.nextOffset = nextOffset;
    }
}
