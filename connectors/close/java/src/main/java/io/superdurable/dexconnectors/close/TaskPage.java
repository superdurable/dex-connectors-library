// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** TaskPage contains a bounded page of Close tasks. */
public final class TaskPage {
    /** Tasks contains the returned task records. */
    public final List<Task> tasks;

    /** HasMore reports whether another page exists. */
    public final boolean hasMore;

    /** Construct the TaskPage value. */
    @JsonCreator
    public TaskPage(
            @JsonProperty("tasks") List<Task> tasks, @JsonProperty("hasMore") boolean hasMore) {
        this.tasks =
                tasks == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(tasks));
        this.hasMore = hasMore;
    }
}
