// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** GetTrackInput identifies one Spotify track and an optional market. */
public final class GetTrackInput {
    /** TrackID is the 22-character ID from a Spotify track URL. */
    public final String trackId;

    /** Market is an optional two-letter ISO country code. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String market;

    /** Construct the typed Spotify GetTrackInput value. */
    @JsonCreator
    public GetTrackInput(
            @JsonProperty("trackId") String trackId, @JsonProperty("market") String market) {
        this.trackId = trackId == null ? "" : trackId;
        this.market = market == null ? "" : market;
    }
}
