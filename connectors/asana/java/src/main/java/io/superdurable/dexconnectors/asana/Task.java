// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;

import java.util.*;

/**
 * Task is the connector's view of one Asana task. Asana's own status vocabulary is the completed
 * flag; section membership carries the workflow state, so moving a task between sections is its
 * status change.
 */
public final class Task {
    /** ID is the task's Asana gid, a decimal string. */
    @JsonProperty("id")
    public final String id;

    /** Name is the task name. */
    @JsonProperty("name")
    public final String name;

    /** ResourceSubtype is default_task, milestone, approval, or another Asana task subtype. */
    @JsonProperty("resourceSubtype")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String resourceSubtype;

    /** IsCompleted reports a completed task. */
    @JsonProperty("isCompleted")
    public final boolean isCompleted;

    /** CompletedAt is when the task was completed, or nil while it is incomplete. */
    @JsonProperty("completedAt")
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Rfc3339NanoTimestamp completedAt;

    /**
     * Assignee is the assigned user, or nil for an unassigned task. Email addresses are never read.
     */
    @JsonProperty("assignee")
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final UserReference assignee;

    /** DueOn is the due date as YYYY-MM-DD, or empty. */
    @JsonProperty("dueOn")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String dueOn;

    /** DueAt is the due date and time, set only for a task with a due time. */
    @JsonProperty("dueAt")
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Rfc3339NanoTimestamp dueAt;

    /** StartOn is the start date as YYYY-MM-DD, or empty. */
    @JsonProperty("startOn")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String startOn;

    /** Memberships lists up to 20 projects that hold the task and the section of each. */
    @JsonProperty("memberships")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<TaskMembership> memberships;

    /** Parent is the parent task of a subtask, or nil. */
    @JsonProperty("parent")
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final TaskReference parent;

    /** Workspace is the task's workspace, returned by getTask and updateTask only. */
    @JsonProperty("workspace")
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final WorkspaceReference workspace;

    /**
     * Notes is the plain-text description, returned by getTask and updateTask only, at most 65536
     * characters.
     */
    @JsonProperty("notes")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String notes;

    /** IsNotesTruncated reports that Notes stopped at 65536 characters. */
    @JsonProperty("isNotesTruncated")
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean isNotesTruncated;

    /** CustomFields lists up to 50 custom field values, returned by getTask and updateTask only. */
    @JsonProperty("customFields")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<CustomFieldValue> customFields;

    /** PermalinkURL is the task's Asana web URL. */
    @JsonProperty("permalinkUrl")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String permalinkUrl;

    /** CreatedAt is when the task was created. */
    @JsonProperty("createdAt")
    public final Rfc3339NanoTimestamp createdAt;

    /**
     * ModifiedAt is when the task, or an association such as a project or comment, last changed.
     */
    @JsonProperty("modifiedAt")
    public final Rfc3339NanoTimestamp modifiedAt;

    /** Construct Task from its wire fields. */
    @JsonCreator
    public Task(
            @JsonProperty("id") String id,
            @JsonProperty("name") String name,
            @JsonProperty("resourceSubtype") String resourceSubtype,
            @JsonProperty("isCompleted") boolean isCompleted,
            @JsonProperty("completedAt") Rfc3339NanoTimestamp completedAt,
            @JsonProperty("assignee") UserReference assignee,
            @JsonProperty("dueOn") String dueOn,
            @JsonProperty("dueAt") Rfc3339NanoTimestamp dueAt,
            @JsonProperty("startOn") String startOn,
            @JsonProperty("memberships") List<TaskMembership> memberships,
            @JsonProperty("parent") TaskReference parent,
            @JsonProperty("workspace") WorkspaceReference workspace,
            @JsonProperty("notes") String notes,
            @JsonProperty("isNotesTruncated") boolean isNotesTruncated,
            @JsonProperty("customFields") List<CustomFieldValue> customFields,
            @JsonProperty("permalinkUrl") String permalinkUrl,
            @JsonProperty("createdAt") Rfc3339NanoTimestamp createdAt,
            @JsonProperty("modifiedAt") Rfc3339NanoTimestamp modifiedAt) {
        this.id = id == null ? "" : id;
        this.name = name == null ? "" : name;
        this.resourceSubtype = resourceSubtype == null ? "" : resourceSubtype;
        this.isCompleted = isCompleted;
        this.completedAt = completedAt;
        this.assignee = assignee;
        this.dueOn = dueOn == null ? "" : dueOn;
        this.dueAt = dueAt;
        this.startOn = startOn == null ? "" : startOn;
        this.memberships =
                memberships == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(memberships));
        this.parent = parent;
        this.workspace = workspace;
        this.notes = notes == null ? "" : notes;
        this.isNotesTruncated = isNotesTruncated;
        this.customFields =
                customFields == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(customFields));
        this.permalinkUrl = permalinkUrl == null ? "" : permalinkUrl;
        this.createdAt = createdAt == null ? Rfc3339NanoTimestamp.ZERO : createdAt;
        this.modifiedAt = modifiedAt == null ? Rfc3339NanoTimestamp.ZERO : modifiedAt;
    }
}
