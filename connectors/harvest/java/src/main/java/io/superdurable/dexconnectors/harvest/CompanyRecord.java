// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** CompanyRecord contains the account's company settings. */
public final class CompanyRecord {
    /** Name is the company name. */
    public final String name;

    /** FullDomain is the Harvest account's domain. */
    public final String fullDomain;

    /** IsActive reports whether the company is active. */
    public final boolean isActive;

    /** WantsTimestampTimers identifies the account's timer style. */
    public final boolean wantsTimestampTimers;

    /** WeeklyCapacitySeconds is the company's weekly capacity in seconds. */
    public final long weeklyCapacitySeconds;

    /** Construct the Harvest CompanyRecord value. */
    @JsonCreator
    public CompanyRecord(
            @JsonProperty("name") String name,
            @JsonProperty("fullDomain") String fullDomain,
            @JsonProperty("isActive") boolean isActive,
            @JsonProperty("wantsTimestampTimers") boolean wantsTimestampTimers,
            @JsonProperty("weeklyCapacitySeconds") long weeklyCapacitySeconds) {
        this.name = name == null ? "" : name;
        this.fullDomain = fullDomain == null ? "" : fullDomain;
        this.isActive = isActive;
        this.wantsTimestampTimers = wantsTimestampTimers;
        this.weeklyCapacitySeconds = weeklyCapacitySeconds;
    }
}
