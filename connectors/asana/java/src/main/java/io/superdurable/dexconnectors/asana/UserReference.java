// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import com.fasterxml.jackson.annotation.*;

/** UserReference identifies an Asana user by gid and display name. */
public final class UserReference {
    /** ID is the user's gid. */
    @JsonProperty("id")
    public final String id;

    /** Name is the user's display name. */
    @JsonProperty("name")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String name;

    /** Construct UserReference from its wire fields. */
    @JsonCreator
    public UserReference(@JsonProperty("id") String id, @JsonProperty("name") String name) {
        this.id = id == null ? "" : id;
        this.name = name == null ? "" : name;
    }
}
