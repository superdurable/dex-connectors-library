// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.ip138;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Token usage returned by IP138. */
public final class GetTokenUsageOutput {
    /** Requests in the current hour. */
    public final long currentHourRequests;

    /** Purchased calls per hour. */
    public final long hourlyAllowance;

    /** Package quota reported by iP138. */
    public final long packageQuota;

    /** Restore the aggregate counts from a Dex result. */
    @JsonCreator
    public GetTokenUsageOutput(
            @JsonProperty("currentHourRequests") long currentHourRequests,
            @JsonProperty("hourlyAllowance") long hourlyAllowance,
            @JsonProperty("packageQuota") long packageQuota) {
        this.currentHourRequests = currentHourRequests;
        this.hourlyAllowance = hourlyAllowance;
        this.packageQuota = packageQuota;
    }
}
