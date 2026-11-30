// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** PlaylistArtist is bounded Spotify artist metadata with an attribution link. */
public final class PlaylistArtist {
    /** ID is the Spotify artist ID when available. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String id;

    /** URI is the Spotify artist URI when available. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String uri;

    /** SpotifyURL links back to this artist on Spotify when available. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String spotifyUrl;

    /** Name is Spotify's unmodified artist name. */
    public final String name;

    /** Construct the typed Spotify PlaylistArtist value. */
    @JsonCreator
    public PlaylistArtist(
            @JsonProperty("id") String id,
            @JsonProperty("uri") String uri,
            @JsonProperty("spotifyUrl") String spotifyUrl,
            @JsonProperty("name") String name) {
        this.id = id == null ? "" : id;
        this.uri = uri == null ? "" : uri;
        this.spotifyUrl = spotifyUrl == null ? "" : spotifyUrl;
        this.name = name == null ? "" : name;
    }
}
