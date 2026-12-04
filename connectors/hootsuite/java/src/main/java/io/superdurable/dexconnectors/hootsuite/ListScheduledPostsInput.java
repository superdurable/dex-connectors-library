// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.hootsuite;

import com.fasterxml.jackson.annotation.*;

/** Filter one page of scheduled outbound messages. */
public final class ListScheduledPostsInput {
    /** Inclusive RFC 3339 UTC start time with a Z suffix. */
    public final String startTime;

    /** Exclusive RFC 3339 UTC end time, at most 28 days after the start. */
    public final String endTime;

    /** Optional Hootsuite profile ID. */
    public final String socialProfileId;

    /** Opaque continuation cursor, or blank for the first page. */
    public final String cursor;

    /** Construct the ListScheduledPostsInput value. */
    @JsonCreator
    public ListScheduledPostsInput(
            @JsonProperty("startTime") String startTime,
            @JsonProperty("endTime") String endTime,
            @JsonProperty("socialProfileId") String socialProfileId,
            @JsonProperty("cursor") String cursor) {
        this.startTime = startTime == null ? "" : startTime;
        this.endTime = endTime == null ? "" : endTime;
        this.socialProfileId = socialProfileId == null ? "" : socialProfileId;
        this.cursor = cursor == null ? "" : cursor;
    }
}
