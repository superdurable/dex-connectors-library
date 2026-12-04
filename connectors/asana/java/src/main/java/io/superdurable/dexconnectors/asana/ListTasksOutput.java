// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** ListTasksOutput is one page of tasks in Asana's order. */
public final class ListTasksOutput {
    /** Tasks lists the page's tasks without notes or custom field values. */
    @JsonProperty("tasks")
    public final List<Task> tasks;

    /** NextOffset continues the list; it is empty on the last page. */
    @JsonProperty("nextOffset")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String nextOffset;

    /** Construct ListTasksOutput from its wire fields. */
    @JsonCreator
    public ListTasksOutput(
            @JsonProperty("tasks") List<Task> tasks,
            @JsonProperty("nextOffset") String nextOffset) {
        this.tasks =
                tasks == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(tasks));
        this.nextOffset = nextOffset == null ? "" : nextOffset;
    }
}
