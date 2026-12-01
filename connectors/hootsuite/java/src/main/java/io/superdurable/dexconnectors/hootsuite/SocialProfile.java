// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.hootsuite;

import com.fasterxml.jackson.annotation.*;

/** One social profile visible to the connected user. */
public final class SocialProfile {
    /** Stable Hootsuite social profile ID. */
    public final String id;

    /** Provider social network type. */
    public final String type;

    /** Account label displayed by Hootsuite. */
    public final String username;

    /** Construct the SocialProfile value. */
    @JsonCreator
    public SocialProfile(
            @JsonProperty("id") String id,
            @JsonProperty("type") String type,
            @JsonProperty("username") String username) {
        this.id = id == null ? "" : id;
        this.type = type == null ? "" : type;
        this.username = username == null ? "" : username;
    }
}
