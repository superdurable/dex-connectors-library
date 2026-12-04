// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** ArtistSummary contains bounded artist metadata and a Spotify attribution link. */
public final class ArtistSummary {
    /** ID is the stable Spotify artist identifier. */
    public final String id;

    /** Name is the artist's display name. */
    public final String name;

    /** SpotifyURL links to the artist on Spotify. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String spotifyUrl;

    /** URI is the Spotify artist URI. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String uri;

    /** Genres are Spotify's genre labels, when present. */
    public final List<String> genres;

    /** Construct the typed Spotify ArtistSummary value. */
    @JsonCreator
    public ArtistSummary(
            @JsonProperty("id") String id,
            @JsonProperty("name") String name,
            @JsonProperty("spotifyUrl") String spotifyUrl,
            @JsonProperty("uri") String uri,
            @JsonProperty("genres") List<String> genres) {
        this.id = id == null ? "" : id;
        this.name = name == null ? "" : name;
        this.spotifyUrl = spotifyUrl == null ? "" : spotifyUrl;
        this.uri = uri == null ? "" : uri;
        this.genres =
                genres == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(genres));
    }
}
