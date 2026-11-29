// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import com.fasterxml.jackson.annotation.*;

/** TaskReference identifies another task, such as a parent. */
public final class TaskReference {
    /** ID is the task's gid. */
    @JsonProperty("id")
    public final String id;

    /** Name is the task name. */
    @JsonProperty("name")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String name;

    /** Construct TaskReference from its wire fields. */
    @JsonCreator
    public TaskReference(@JsonProperty("id") String id, @JsonProperty("name") String name) {
        this.id = id == null ? "" : id;
        this.name = name == null ? "" : name;
    }
}
