// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.xtwitter;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Public X user identity and display name. */
public final class UserMetadata {
    /** Numeric X user ID. */
    public final String id;

    /** Public display name. */
    public final String name;

    /** Public handle returned by X. */
    public final String username;

    /** Construct the public X user identity and display name. */
    @JsonCreator
    public UserMetadata(
            @JsonProperty("id") String id,
            @JsonProperty("name") String name,
            @JsonProperty("username") String username) {
        this.id = id == null ? "" : id;
        this.name = name == null ? "" : name;
        this.username = username == null ? "" : username;
    }
}
