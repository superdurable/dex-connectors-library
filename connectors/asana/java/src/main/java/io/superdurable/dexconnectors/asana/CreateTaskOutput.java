// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;

/**
 * CreateTaskOutput identifies the created task. On providerRejected and uncertain, TaskID is empty
 * and the requested name and container are echoed so the application can reconcile.
 */
public final class CreateTaskOutput {
    /** TaskID is the new task's gid. */
    @JsonProperty("taskId")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String taskId;

    /** Name echoes the requested name. */
    @JsonProperty("name")
    public final String name;

    /** ProjectID echoes the requested project. */
    @JsonProperty("projectId")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String projectId;

    /** SectionID echoes the requested section. */
    @JsonProperty("sectionId")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String sectionId;

    /** WorkspaceID echoes the requested workspace. */
    @JsonProperty("workspaceId")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String workspaceId;

    /** PermalinkURL is the new task's Asana web URL. */
    @JsonProperty("permalinkUrl")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String permalinkUrl;

    /** CreatedAt is when Asana created the task. */
    @JsonProperty("createdAt")
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Rfc3339NanoTimestamp createdAt;

    /** Construct CreateTaskOutput from its wire fields. */
    @JsonCreator
    public CreateTaskOutput(
            @JsonProperty("taskId") String taskId,
            @JsonProperty("name") String name,
            @JsonProperty("projectId") String projectId,
            @JsonProperty("sectionId") String sectionId,
            @JsonProperty("workspaceId") String workspaceId,
            @JsonProperty("permalinkUrl") String permalinkUrl,
            @JsonProperty("createdAt") Rfc3339NanoTimestamp createdAt) {
        this.taskId = taskId == null ? "" : taskId;
        this.name = name == null ? "" : name;
        this.projectId = projectId == null ? "" : projectId;
        this.sectionId = sectionId == null ? "" : sectionId;
        this.workspaceId = workspaceId == null ? "" : workspaceId;
        this.permalinkUrl = permalinkUrl == null ? "" : permalinkUrl;
        this.createdAt = createdAt;
    }
}
