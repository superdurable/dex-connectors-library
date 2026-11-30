// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mixpanel;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** QueriedProfiles contains only identities, never arbitrary profile properties. */
public final class QueriedProfiles {
    /** DistinctIDs contains the matching profile identities. */
    public final List<String> distinctIDs;

    /** Construct the QueriedProfiles wire value. */
    @JsonCreator
    public QueriedProfiles(@JsonProperty("distinctIDs") List<String> distinctIDs) {
        this.distinctIDs = distinctIDs == null ? Collections.emptyList() : distinctIDs;
    }
}
