// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import com.fasterxml.jackson.annotation.*;

/** Compact Asana task change delivered by the project event stream. */
public final class TaskChangedEvent {
    /** Gid of the watched project. */
    @JsonProperty("projectId")
    public final String projectId;

    /** Action reported for the task. */
    @JsonProperty("action")
    public final TaskChangeAction action;

    /** Changed task or subtask. */
    @JsonProperty("task")
    public final TaskReference task;

    /** Task subtype supplied by Asana. */
    @JsonProperty("taskSubtype")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String taskSubtype;

    /** Changed task field, when reported. */
    @JsonProperty("changedField")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String changedField;

    /** Operation performed on that field. */
    @JsonProperty("changeAction")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String changeAction;

    /** Associated project, section or parent task. */
    @JsonProperty("parent")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final EventParentReference parent;

    /** User responsible for the event, when known. */
    @JsonProperty("user")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final UserReference user;

    /** Original provider timestamp, including its offset. */
    @JsonProperty("occurredAt")
    public final String occurredAt;

    /** Construct the TaskChangedEvent from its wire fields. */
    @JsonCreator
    public TaskChangedEvent(
            @JsonProperty("projectId") String projectId,
            @JsonProperty("action") TaskChangeAction action,
            @JsonProperty("task") TaskReference task,
            @JsonProperty("taskSubtype") String taskSubtype,
            @JsonProperty("changedField") String changedField,
            @JsonProperty("changeAction") String changeAction,
            @JsonProperty("parent") EventParentReference parent,
            @JsonProperty("user") UserReference user,
            @JsonProperty("occurredAt") String occurredAt) {
        this.projectId = projectId == null ? "" : projectId;
        this.action = action;
        this.task = task;
        this.taskSubtype = taskSubtype == null ? "" : taskSubtype;
        this.changedField = changedField == null ? "" : changedField;
        this.changeAction = changeAction == null ? "" : changeAction;
        this.parent = parent;
        this.user = user;
        this.occurredAt = occurredAt == null ? "" : occurredAt;
    }
}
