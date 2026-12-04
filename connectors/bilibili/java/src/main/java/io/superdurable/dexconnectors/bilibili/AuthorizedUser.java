// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.bilibili;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Public identity of the user who authorized the application. */
public final class AuthorizedUser {
    /** Application-scoped user identifier. */
    public final String openID;

    /** Public nickname. */
    public final String name;

    /** Restore the provider identity from a Dex result. */
    @JsonCreator
    public AuthorizedUser(
            @JsonProperty("openID") String openID, @JsonProperty("name") String name) {
        this.openID = openID;
        this.name = name;
    }
}
