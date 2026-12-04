// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** TrackSummary is bounded Spotify track metadata without audio or artwork. */
public final class TrackSummary {
    /** ID is the stable Spotify track identifier. */
    public final String id;

    /** Name is the track title. */
    public final String name;

    /** SpotifyURL links to the track on Spotify. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String spotifyUrl;

    /** URI is the Spotify track URI. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String uri;

    /** DurationMilliseconds is the track length in milliseconds. */
    public final long durationMilliseconds;

    /** Artists are the track artists in provider order. */
    public final List<PlaylistArtist> artists;

    /** Album is present for full tracks and omitted for album-track listings. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final AlbumSummary album;

    /** Construct the typed Spotify TrackSummary value. */
    @JsonCreator
    public TrackSummary(
            @JsonProperty("id") String id,
            @JsonProperty("name") String name,
            @JsonProperty("spotifyUrl") String spotifyUrl,
            @JsonProperty("uri") String uri,
            @JsonProperty("durationMilliseconds") long durationMilliseconds,
            @JsonProperty("artists") List<PlaylistArtist> artists,
            @JsonProperty("album") AlbumSummary album) {
        this.id = id == null ? "" : id;
        this.name = name == null ? "" : name;
        this.spotifyUrl = spotifyUrl == null ? "" : spotifyUrl;
        this.uri = uri == null ? "" : uri;
        this.durationMilliseconds = durationMilliseconds;
        this.artists =
                artists == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(artists));
        this.album = album;
    }
}
