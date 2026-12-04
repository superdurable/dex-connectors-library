// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.hootsuite;

import com.fasterxml.jackson.annotation.*;

/** Schedule a text message on a Hootsuite social profile. */
public final class SchedulePostInput {
    /** Message text; the destination network may impose a smaller limit. */
    public final String text;

    /** Decimal profile ID returned by listing social profiles. */
    public final String socialProfileId;

    /** RFC 3339 UTC send time ending in Z. */
    public final String scheduledSendTime;

    /** Construct the SchedulePostInput value. */
    @JsonCreator
    public SchedulePostInput(
            @JsonProperty("text") String text,
            @JsonProperty("socialProfileId") String socialProfileId,
            @JsonProperty("scheduledSendTime") String scheduledSendTime) {
        this.text = text == null ? "" : text;
        this.socialProfileId = socialProfileId == null ? "" : socialProfileId;
        this.scheduledSendTime = scheduledSendTime == null ? "" : scheduledSendTime;
    }
}
