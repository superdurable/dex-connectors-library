// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** PlaylistTrack is one available Spotify track and its playlist metadata. */
public final class PlaylistTrack {
    /** Position is the track's zero-based position in the playlist page's current snapshot. */
    public final long position;

    /** AddedAt is when Spotify reports the item was added. Old playlist items may omit it. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final String addedAt;

    /** AddedByUserID is the Spotify user ID that added the item, when available. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String addedByUserId;

    /** IsLocal reports that the item refers to a local file instead of Spotify-hosted content. */
    public final boolean isLocal;

    /** ID is the Spotify track ID. Local files may omit it. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String id;

    /** URI is Spotify's track or local-file URI. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String uri;

    /** SpotifyURL links back to this track on Spotify when one is available. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String spotifyUrl;

    /** Name is Spotify's unmodified track name. */
    public final String name;

    /** Artists are Spotify's track artists in provider order. */
    public final List<PlaylistArtist> artists;

    /** Album is the Spotify album on which the track appears. */
    public final PlaylistAlbum album;

    /** DurationMilliseconds is Spotify's track duration in milliseconds. */
    public final long durationMilliseconds;

    /** Explicit reports Spotify's explicit-content classification. */
    public final boolean explicit;

    /** IsPlayable is Spotify's market-specific playability when the API includes it. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Boolean isPlayable;

    /** DiscNumber is the track's disc number within the album. */
    public final long discNumber;

    /** TrackNumber is the track's number on its disc. */
    public final long trackNumber;

    /** Construct the typed Spotify PlaylistTrack value. */
    @JsonCreator
    public PlaylistTrack(
            @JsonProperty("position") long position,
            @JsonProperty("addedAt") String addedAt,
            @JsonProperty("addedByUserId") String addedByUserId,
            @JsonProperty("isLocal") boolean isLocal,
            @JsonProperty("id") String id,
            @JsonProperty("uri") String uri,
            @JsonProperty("spotifyUrl") String spotifyUrl,
            @JsonProperty("name") String name,
            @JsonProperty("artists") List<PlaylistArtist> artists,
            @JsonProperty("album") PlaylistAlbum album,
            @JsonProperty("durationMilliseconds") long durationMilliseconds,
            @JsonProperty("explicit") boolean explicit,
            @JsonProperty("isPlayable") Boolean isPlayable,
            @JsonProperty("discNumber") long discNumber,
            @JsonProperty("trackNumber") long trackNumber) {
        this.position = position;
        this.addedAt = addedAt;
        this.addedByUserId = addedByUserId == null ? "" : addedByUserId;
        this.isLocal = isLocal;
        this.id = id == null ? "" : id;
        this.uri = uri == null ? "" : uri;
        this.spotifyUrl = spotifyUrl == null ? "" : spotifyUrl;
        this.name = name == null ? "" : name;
        this.artists =
                artists == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(artists));
        this.album = album;
        this.durationMilliseconds = durationMilliseconds;
        this.explicit = explicit;
        this.isPlayable = isPlayable;
        this.discNumber = discNumber;
        this.trackNumber = trackNumber;
    }
}
