// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** Absolute fields to set on a Harvest company. */
public final class UpdateCompanyInput {
    /**
     * WantsTimestampTimers selects start-and-end tracking when true, or duration tracking when
     * false.
     */
    public final Boolean wantsTimestampTimers;

    /** WeeklyCapacitySeconds is the positive number of working seconds per week. */
    public final Long weeklyCapacitySeconds;

    /** Construct the update. Null fields retain their provider values. */
    @JsonCreator
    public UpdateCompanyInput(
            @JsonProperty("wantsTimestampTimers") Boolean wantsTimestampTimers,
            @JsonProperty("weeklyCapacitySeconds") Long weeklyCapacitySeconds) {
        this.wantsTimestampTimers = wantsTimestampTimers;
        this.weeklyCapacitySeconds = weeklyCapacitySeconds;
    }
}
