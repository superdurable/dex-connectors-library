// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mixpanel;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** QueryProfilesInput selects a user profile by its distinct ID. */
public final class QueryProfilesInput {
    /** DistinctID is the user identity in Mixpanel. */
    public final String distinctID;

    /** Construct the QueryProfilesInput wire value. */
    @JsonCreator
    public QueryProfilesInput(@JsonProperty("distinctID") String distinctID) {
        this.distinctID = distinctID == null ? "" : distinctID;
    }
}
