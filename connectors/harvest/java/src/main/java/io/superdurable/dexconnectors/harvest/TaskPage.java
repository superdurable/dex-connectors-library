// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** TaskPage contains a task page and cursor. */
public final class TaskPage {
    /** Tasks are the records in this page. */
    public final List<TaskRecord> tasks;

    /** NextCursor is blank on the final page. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String nextCursor;

    /** Construct the Harvest TaskPage value. */
    @JsonCreator
    public TaskPage(
            @JsonProperty("tasks") List<TaskRecord> tasks,
            @JsonProperty("nextCursor") String nextCursor) {
        this.tasks = tasks == null ? Collections.emptyList() : tasks;
        this.nextCursor = nextCursor == null ? "" : nextCursor;
    }
}
