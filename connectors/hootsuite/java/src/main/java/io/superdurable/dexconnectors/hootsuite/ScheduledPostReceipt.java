// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.hootsuite;

import com.fasterxml.jackson.annotation.*;

/** Identity and provider state of a scheduled message. */
public final class ScheduledPostReceipt {
    /** Hootsuite message ID. */
    public final String id;

    /** State reported by Hootsuite. */
    public final String state;

    /** Requested destination profile ID. */
    public final String socialProfileId;

    /** Construct the ScheduledPostReceipt value. */
    @JsonCreator
    public ScheduledPostReceipt(
            @JsonProperty("id") String id,
            @JsonProperty("state") String state,
            @JsonProperty("socialProfileId") String socialProfileId) {
        this.id = id == null ? "" : id;
        this.state = state == null ? "" : state;
        this.socialProfileId = socialProfileId == null ? "" : socialProfileId;
    }
}
