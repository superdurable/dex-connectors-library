// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.hootsuite;

import com.fasterxml.jackson.annotation.*;

/** Projected metadata for an outbound post scheduled for delivery. */
public final class ScheduledPost {
    /** Stable Hootsuite message ID. */
    public final String id;

    /** Provider state for the scheduled message. */
    public final String state;

    /** Destination profile ID. */
    public final String socialProfileId;

    /** Scheduled send time in UTC. */
    public final String scheduledSendTime;

    /** Construct the ScheduledPost value. */
    @JsonCreator
    public ScheduledPost(
            @JsonProperty("id") String id,
            @JsonProperty("state") String state,
            @JsonProperty("socialProfileId") String socialProfileId,
            @JsonProperty("scheduledSendTime") String scheduledSendTime) {
        this.id = id == null ? "" : id;
        this.state = state == null ? "" : state;
        this.socialProfileId = socialProfileId == null ? "" : socialProfileId;
        this.scheduledSendTime = scheduledSendTime == null ? "" : scheduledSendTime;
    }
}
