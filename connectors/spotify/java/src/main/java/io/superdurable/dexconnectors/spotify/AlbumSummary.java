// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** AlbumSummary contains album metadata and Spotify attribution links. */
public final class AlbumSummary {
    /** ID is the stable Spotify album identifier. */
    public final String id;

    /** Name is the album title. */
    public final String name;

    /** SpotifyURL links to the album on Spotify. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String spotifyUrl;

    /** URI is the Spotify album URI. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String uri;

    /** ReleaseDate is a year, year-month, or full date as reported by Spotify. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String releaseDate;

    /** TotalTracks is the album's track count. */
    public final long totalTracks;

    /** Artists are the album artists in provider order. */
    public final List<PlaylistArtist> artists;

    /** Construct the typed Spotify AlbumSummary value. */
    @JsonCreator
    public AlbumSummary(
            @JsonProperty("id") String id,
            @JsonProperty("name") String name,
            @JsonProperty("spotifyUrl") String spotifyUrl,
            @JsonProperty("uri") String uri,
            @JsonProperty("releaseDate") String releaseDate,
            @JsonProperty("totalTracks") long totalTracks,
            @JsonProperty("artists") List<PlaylistArtist> artists) {
        this.id = id == null ? "" : id;
        this.name = name == null ? "" : name;
        this.spotifyUrl = spotifyUrl == null ? "" : spotifyUrl;
        this.uri = uri == null ? "" : uri;
        this.releaseDate = releaseDate == null ? "" : releaseDate;
        this.totalTracks = totalTracks;
        this.artists =
                artists == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(artists));
    }
}
