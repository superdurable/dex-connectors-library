// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.udesk;

import com.fasterxml.jackson.annotation.*;

/** Public fields of an account-defined ticket status. */
public final class TicketStatus {
    /** Stable Udesk status identifier. */
    public final long statusId;

    /** Account-configured Chinese name. */
    public final String name;

    /** Provider-generated English name. */
    public final String englishName;

    /** Whether the status is available to users. */
    public final boolean enabled;

    /** Provider color, empty when unassigned. */
    public final String color;

    /** Construct one status from its provider fields. */
    @JsonCreator
    public TicketStatus(
            @JsonProperty("statusId") long statusId,
            @JsonProperty("name") String name,
            @JsonProperty("englishName") String englishName,
            @JsonProperty("enabled") boolean enabled,
            @JsonProperty("color") String color) {
        this.statusId = statusId;
        this.name = name;
        this.englishName = englishName;
        this.enabled = enabled;
        this.color = color;
    }
}
