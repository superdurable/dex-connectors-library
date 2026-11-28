// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.instagrambusiness;

import com.fasterxml.jackson.annotation.*;

/** Public Instagram account identity and media count. */
public final class InstagramAccount {
    /** Stable account ID. */
    public final String id;

    /** Public Instagram username. */
    public final String username;

    /** Nonnegative published media count. */
    public final long mediaCount;

    /** Construct the wire value for this result. */
    @JsonCreator
    public InstagramAccount(
            @JsonProperty("id") String id,
            @JsonProperty("username") String username,
            @JsonProperty("mediaCount") long mediaCount) {
        this.id = id == null ? "" : id;
        this.username = username == null ? "" : username;
        this.mediaCount = mediaCount;
    }
}
