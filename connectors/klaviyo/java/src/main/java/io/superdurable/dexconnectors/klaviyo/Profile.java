// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.klaviyo;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Identity fields returned for a Klaviyo profile. */
public final class Profile {
    /** Klaviyo profile ID. */
    public final String id;

    /** Email address when returned by Klaviyo. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String email;

    /** Construct the Profile wire value. */
    @JsonCreator
    public Profile(@JsonProperty("id") String id, @JsonProperty("email") String email) {
        this.id = id == null ? "" : id;
        this.email = email == null ? "" : email;
    }
}
