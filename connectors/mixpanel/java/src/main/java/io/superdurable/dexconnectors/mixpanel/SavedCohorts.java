// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mixpanel;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** SavedCohorts contains a bounded list of saved cohort metadata. */
public final class SavedCohorts {
    /** Cohorts are returned in Mixpanel's order. */
    public final List<SavedCohort> cohorts;

    /** Construct the SavedCohorts wire value. */
    @JsonCreator
    public SavedCohorts(@JsonProperty("cohorts") List<SavedCohort> cohorts) {
        this.cohorts = cohorts == null ? Collections.emptyList() : cohorts;
    }
}
