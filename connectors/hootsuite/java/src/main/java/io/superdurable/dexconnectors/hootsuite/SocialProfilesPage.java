// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.hootsuite;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Bounded list of visible publishing profiles. */
public final class SocialProfilesPage {
    /** Social profiles in provider order. */
    public final List<SocialProfile> profiles;

    /** Construct the SocialProfilesPage value. */
    @JsonCreator
    public SocialProfilesPage(@JsonProperty("profiles") List<SocialProfile> profiles) {
        this.profiles =
                profiles == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(profiles));
    }
}
