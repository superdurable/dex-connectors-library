// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** TimeEntryPage contains tracked time and a cursor for the next page. */
public final class TimeEntryPage {
    /** TimeEntries contains the returned Harvest time records. */
    public final List<TimeEntry> timeEntries;

    /** NextCursor selects the next page; blank means this was the last page. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String nextCursor;

    /** Construct the Harvest TimeEntryPage value. */
    @JsonCreator
    public TimeEntryPage(
            @JsonProperty("timeEntries") List<TimeEntry> timeEntries,
            @JsonProperty("nextCursor") String nextCursor) {
        this.timeEntries = timeEntries == null ? Collections.emptyList() : timeEntries;
        this.nextCursor = nextCursor == null ? "" : nextCursor;
    }
}
