// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mixpanel;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** SavedCohort contains non-secret metadata about a saved cohort. */
public final class SavedCohort {
    /** ID is the Mixpanel cohort identifier. */
    public final long id;

    /** Name is the cohort display name. */
    public final String name;

    /** Count is the current approximate member count. */
    public final long count;

    /** Construct the SavedCohort wire value. */
    @JsonCreator
    public SavedCohort(
            @JsonProperty("id") long id,
            @JsonProperty("name") String name,
            @JsonProperty("count") long count) {
        this.id = id;
        this.name = name == null ? "" : name;
        this.count = count;
    }
}
