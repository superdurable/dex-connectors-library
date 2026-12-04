// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** GetPlaylistInput identifies a playlist visible to the authorized user. */
public final class GetPlaylistInput {
    /** PlaylistID is the 22-character Spotify playlist identifier from a Spotify playlist URL. */
    public final String playlistId;

    /** Construct the typed Spotify GetPlaylistInput value. */
    @JsonCreator
    public GetPlaylistInput(@JsonProperty("playlistId") String playlistId) {
        this.playlistId = playlistId == null ? "" : playlistId;
    }
}
