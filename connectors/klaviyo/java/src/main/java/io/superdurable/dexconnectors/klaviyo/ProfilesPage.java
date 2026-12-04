// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.klaviyo;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Ordered profiles and the cursor for the next page. */
public final class ProfilesPage {
    /** Profile identities in provider order. */
    public final List<Profile> profiles;

    /** Continuation cursor. Empty on the last page. */
    public final String nextCursor;

    /** Construct the ProfilesPage wire value. */
    @JsonCreator
    public ProfilesPage(
            @JsonProperty("profiles") List<Profile> profiles,
            @JsonProperty("nextCursor") String nextCursor) {
        this.profiles = profiles == null ? Collections.emptyList() : profiles;
        this.nextCursor = nextCursor == null ? "" : nextCursor;
    }
}
