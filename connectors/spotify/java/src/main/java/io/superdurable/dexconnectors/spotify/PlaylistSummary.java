// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** PlaylistSummary contains bounded metadata and a link back to Spotify. */
public final class PlaylistSummary {
    /** ID is the stable Spotify playlist identifier. */
    public final String id;

    /** Name is the playlist name. */
    public final String name;

    /** Description is the playlist owner's text, when available. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String description;

    /** OwnerUserID identifies the playlist owner. */
    public final String ownerUserId;

    /** SpotifyURL links to the playlist on Spotify. */
    public final String spotifyUrl;

    /** SnapshotID identifies the playlist version at the time of this read. */
    public final String snapshotId;

    /** Public indicates profile visibility; nil means Spotify did not specify it. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    @JsonProperty("public")
    public final Boolean isPublic;

    /** Construct the typed Spotify PlaylistSummary value. */
    @JsonCreator
    public PlaylistSummary(
            @JsonProperty("id") String id,
            @JsonProperty("name") String name,
            @JsonProperty("description") String description,
            @JsonProperty("ownerUserId") String ownerUserId,
            @JsonProperty("spotifyUrl") String spotifyUrl,
            @JsonProperty("snapshotId") String snapshotId,
            @JsonProperty("public") Boolean isPublic) {
        this.id = id == null ? "" : id;
        this.name = name == null ? "" : name;
        this.description = description == null ? "" : description;
        this.ownerUserId = ownerUserId == null ? "" : ownerUserId;
        this.spotifyUrl = spotifyUrl == null ? "" : spotifyUrl;
        this.snapshotId = snapshotId == null ? "" : snapshotId;
        this.isPublic = isPublic;
    }
}
