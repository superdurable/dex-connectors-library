// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import com.fasterxml.jackson.annotation.*;

/** TaskMembership is one project that holds a task, with the task's section in it. */
public final class TaskMembership {
    /** Project is the project. */
    @JsonProperty("project")
    public final ProjectReference project;

    /** Section is the task's section in the project, or nil when Asana reports none. */
    @JsonProperty("section")
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final SectionReference section;

    /** Construct TaskMembership from its wire fields. */
    @JsonCreator
    public TaskMembership(
            @JsonProperty("project") ProjectReference project,
            @JsonProperty("section") SectionReference section) {
        this.project = project;
        this.section = section;
    }
}
