// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** ListUserPlaylistsInput selects one page from the authenticated user's playlists. */
public final class ListUserPlaylistsInput {
    /** Limit is 1 through 50; zero uses 20 playlists per page. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long limit;

    /** Offset is the zero-based starting playlist position. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long offset;

    /** Construct the typed Spotify ListUserPlaylistsInput value. */
    @JsonCreator
    public ListUserPlaylistsInput(
            @JsonProperty("limit") long limit, @JsonProperty("offset") long offset) {
        this.limit = limit;
        this.offset = offset;
    }
}
