// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/**
 * CreateTaskInput describes one task. Set exactly one of ProjectID and WorkspaceID; SectionID
 * requires ProjectID.
 */
public final class CreateTaskInput {
    /** Name is the one-line task name, at most 1024 characters. */
    @JsonProperty("name")
    public final String name;

    /** Notes is the plain-text description, at most 65536 characters; blank sends none. */
    @JsonProperty("notes")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String notes;

    /** ProjectID adds the task to this project gid; its workspace becomes the task's workspace. */
    @JsonProperty("projectId")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String projectId;

    /**
     * SectionID places the task in this section of ProjectID; blank uses the project's default
     * section.
     */
    @JsonProperty("sectionId")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String sectionId;

    /** WorkspaceID creates the task in this workspace gid without a project. */
    @JsonProperty("workspaceId")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String workspaceId;

    /**
     * AssigneeID assigns the task to me, a user gid, or the email address of a workspace member;
     * blank leaves it unassigned.
     */
    @JsonProperty("assigneeId")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String assigneeId;

    /** DueOn is the due date as YYYY-MM-DD; blank sends none. */
    @JsonProperty("dueOn")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String dueOn;

    /** CustomFields sets up to 20 text, number, enum, or multi-enum custom field values. */
    @JsonProperty("customFields")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<CustomFieldValueInput> customFields;

    /** Construct CreateTaskInput from its wire fields. */
    @JsonCreator
    public CreateTaskInput(
            @JsonProperty("name") String name,
            @JsonProperty("notes") String notes,
            @JsonProperty("projectId") String projectId,
            @JsonProperty("sectionId") String sectionId,
            @JsonProperty("workspaceId") String workspaceId,
            @JsonProperty("assigneeId") String assigneeId,
            @JsonProperty("dueOn") String dueOn,
            @JsonProperty("customFields") List<CustomFieldValueInput> customFields) {
        this.name = name == null ? "" : name;
        this.notes = notes == null ? "" : notes;
        this.projectId = projectId == null ? "" : projectId;
        this.sectionId = sectionId == null ? "" : sectionId;
        this.workspaceId = workspaceId == null ? "" : workspaceId;
        this.assigneeId = assigneeId == null ? "" : assigneeId;
        this.dueOn = dueOn == null ? "" : dueOn;
        this.customFields =
                customFields == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(customFields));
    }
}
