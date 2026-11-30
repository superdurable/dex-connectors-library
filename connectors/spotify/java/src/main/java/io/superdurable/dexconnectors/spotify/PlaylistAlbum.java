// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** PlaylistAlbum is bounded Spotify album metadata with an attribution link. */
public final class PlaylistAlbum {
    /** ID is the Spotify album ID when available. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String id;

    /** URI is the Spotify album URI when available. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String uri;

    /** SpotifyURL links back to this album on Spotify when available. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String spotifyUrl;

    /** Name is Spotify's unmodified album name. */
    public final String name;

    /** ReleaseDate is Spotify's year, year-month, or full release date. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String releaseDate;

    /** ReleaseDatePrecision is year, month, or day when Spotify supplies a release date. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String releaseDatePrecision;

    /** Artists are Spotify's album artists in provider order. */
    public final List<PlaylistArtist> artists;

    /** Construct the typed Spotify PlaylistAlbum value. */
    @JsonCreator
    public PlaylistAlbum(
            @JsonProperty("id") String id,
            @JsonProperty("uri") String uri,
            @JsonProperty("spotifyUrl") String spotifyUrl,
            @JsonProperty("name") String name,
            @JsonProperty("releaseDate") String releaseDate,
            @JsonProperty("releaseDatePrecision") String releaseDatePrecision,
            @JsonProperty("artists") List<PlaylistArtist> artists) {
        this.id = id == null ? "" : id;
        this.uri = uri == null ? "" : uri;
        this.spotifyUrl = spotifyUrl == null ? "" : spotifyUrl;
        this.name = name == null ? "" : name;
        this.releaseDate = releaseDate == null ? "" : releaseDate;
        this.releaseDatePrecision = releaseDatePrecision == null ? "" : releaseDatePrecision;
        this.artists =
                artists == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(artists));
    }
}
