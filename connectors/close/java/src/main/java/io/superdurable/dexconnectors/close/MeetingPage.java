// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** MeetingPage contains a bounded page of meeting activities. */
public final class MeetingPage {
    /** Meetings contains the returned activities. */
    public final List<MeetingActivity> meetings;

    /** HasMore reports whether another page exists. */
    public final boolean hasMore;

    /** Construct the MeetingPage value. */
    @JsonCreator
    public MeetingPage(
            @JsonProperty("meetings") List<MeetingActivity> meetings,
            @JsonProperty("hasMore") boolean hasMore) {
        this.meetings =
                meetings == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(meetings));
        this.hasMore = hasMore;
    }
}
