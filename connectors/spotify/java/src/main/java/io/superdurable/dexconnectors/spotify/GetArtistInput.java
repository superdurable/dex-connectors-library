// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** GetArtistInput identifies one Spotify artist. */
public final class GetArtistInput {
    /** ArtistID is the 22-character ID from a Spotify artist URL. */
    public final String artistId;

    /** Construct the typed Spotify GetArtistInput value. */
    @JsonCreator
    public GetArtistInput(@JsonProperty("artistId") String artistId) {
        this.artistId = artistId == null ? "" : artistId;
    }
}
